from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user
from ..models import Pass, Employee, Visitor, Vehicle, PersonEntry, VehicleEntry, db, Incident, Checkpoint
from datetime import datetime
import dateutil.parser

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.role != 'admin':
            return jsonify({'error': 'Access denied: Admin only'}), 403
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def admin_dashboard():
    return render_template('admin/dashboard.html')

# === Страница управления сотрудниками ===
@admin_bp.route('/employees', methods=['GET'])
@admin_required
def employees_page():
    employees = Employee.query.all()
    return render_template('admin/employees.html', employees=employees)

# === Добавление сотрудника ===
@admin_bp.route('/api/employee', methods=['POST'])
@admin_required
def add_employee():
    data = request.form
    try:
        # Получаем последний ID и генерируем новый
        last_emp = db.session.query(Employee).order_by(Employee.id_employee.desc()).first()
        if last_emp:
            last_num = int(last_emp.id_employee[3:])  # Берём число после "EMP"
            new_id = f"EMP{last_num + 1:03d}"
        else:
            new_id = "EMP001"

        employee = Employee(
            id_employee=new_id,
            fio=data['fio'],
            department=data['department'],
            position=data['position'],
            phone=data.get('phone'),
            email=data.get('email'),
            hire_date=dateutil.parser.parse(data['hire_date']).date(),
            photo_path=data.get('photo_path'),
            is_active=True
        )
        db.session.add(employee)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Сотрудник добавлен', 'id': new_id})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 400


# === Получение данных сотрудника (для редактирования) ===
@admin_bp.route('/api/employee/<id_emp>', methods=['GET'])
@admin_required
def get_employee(id_emp):
    employee = Employee.query.get(id_emp)
    if not employee:
        return jsonify({'error': 'Сотрудник не найден'}), 404

    return jsonify({
        'id_employee': employee.id_employee,
        'fio': employee.fio,
        'department': employee.department,
        'position': employee.position,
        'phone': employee.phone,
        'email': employee.email,
        'hire_date': employee.hire_date.isoformat(),
        'photo_path': employee.photo_path
    })

# === Редактирование сотрудника ===
@admin_bp.route('/api/employee/<id_emp>', methods=['POST'])
@admin_required
def update_employee(id_emp):
    employee = Employee.query.get(id_emp)
    if not employee:
        return jsonify({'success': False, 'message': 'Сотрудник не найден'}), 404

    data = request.form
    try:
        employee.fio = data['fio']
        employee.department = data['department']
        employee.position = data['position']
        employee.phone = data.get('phone')
        employee.email = data.get('email')
        employee.hire_date = dateutil.parser.parse(data['hire_date']).date()
        employee.photo_path = data.get('photo_path')
        db.session.commit()
        return jsonify({'success': True, 'message': 'Данные обновлены'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 400

# === Страница: форма отчёта (GET) ===
@admin_bp.route('/generate_report', methods=['GET'])
@admin_required
def generate_report_page():
    return render_template('admin/report.html')

# === API: генерация данных (POST/GET) ===
@admin_bp.route('/api/report', methods=['GET'])
@admin_required
def generate_report():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    entity_type = request.args.get('type')

    if not start_date or not end_date:
        return jsonify({'error': 'start_date and end_date required'}), 400

    try:
        start = dateutil.parser.parse(start_date)
        end = dateutil.parser.parse(end_date)
    except:
        return jsonify({'error': 'Invalid date format'}), 400

    if entity_type == 'employees':
        entries = PersonEntry.query.filter(PersonEntry.entry_time.between(start, end)).all()
    elif entity_type == 'vehicles':
        entries = VehicleEntry.query.filter(VehicleEntry.entry_time.between(start, end)).all()
    elif entity_type == 'visitors':
        visitor_passes = db.session.query(Pass.id_pass).filter(Pass.visitor_id.isnot(None)).subquery()
        entries = PersonEntry.query.filter(
            PersonEntry.pass_id.in_(visitor_passes),
            PersonEntry.entry_time.between(start, end)
        ).all()
    else:
        return jsonify({'error': 'Invalid entity type'}), 400

    report_data = [{
        'id': getattr(entry, 'id_entry', None) or getattr(entry, 'id_vehicle_entry', None),
        'entry_time': entry.entry_time.isoformat(),
        'direction': 'in' if entry.direction else 'out'
    } for entry in entries]

    return jsonify({'report': report_data})

# === Страница управления пропусками ===
@admin_bp.route('/passes', methods=['GET'])
@admin_required
def passes_page():
    passes = Pass.query.all()
    employees = Employee.query.filter_by(is_active=True).all()
    return render_template('admin/passes.html', passes=passes, employees=employees)

# === Выдача пропуска ===
@admin_bp.route('/api/pass', methods=['POST'])
@admin_required
def issue_pass():
    data = request.form
    try:
        # Генерация ID пропуска
        last_pass = db.session.query(Pass).order_by(Pass.id_pass.desc()).first()
        new_id = f"P{int(last_pass.id_pass[1:]) + 1:06d}" if last_pass else "P000001"

        new_pass = Pass(
            id_pass=new_id,
            pass_number=data['pass_number'],
            pass_type=data['pass_type'],  # 'permanent', 'guest'
            issue_date=dateutil.parser.parse(data['issue_date']).date(),
            expiry_date=dateutil.parser.parse(data['expiry_date']).date(),
            access_level=data['access_level'],
            status=True,
            employee_id=data.get('employee_id') if data['pass_type'] == 'permanent' else None,
            visitor_id=data.get('visitor_id') if data['pass_type'] == 'guest' else None,
            nfc_uid=data.get('nfc_uid')
        )
        db.session.add(new_pass)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Пропуск выдан', 'id': new_id})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 400

# === Блокировка/разблокировка ===
@admin_bp.route('/api/pass/<pass_id>/toggle', methods=['POST'])
@admin_required
def toggle_pass_status(pass_id):
    p = Pass.query.get(pass_id)
    if not p:
        return jsonify({'success': False, 'message': 'Пропуск не найден'}), 404
    p.status = not p.status
    db.session.commit()
    action = "разблокирован" if p.status else "заблокирован"
    return jsonify({'success': True, 'message': f'Пропуск {action}'})

# === Удаление пропуска ===
@admin_bp.route('/api/pass/<pass_id>', methods=['DELETE'])
@admin_required
def delete_pass(pass_id):
    p = Pass.query.get(pass_id)
    if not p:
        return jsonify({'success': False, 'message': 'Пропуск не найден'}), 404
    db.session.delete(p)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Пропуск удалён'})

# Страница инцидентов
@admin_bp.route('/incidents', methods=['GET'])
@admin_required
def incidents_page():
    incidents = Incident.query.order_by(Incident.incident_time.desc()).all()
    checkpoints = Checkpoint.query.filter_by(is_active=True).all()
    return render_template('admin/incidents.html', incidents=incidents, checkpoints=checkpoints)

# API: создание инцидента (вручную)
@admin_bp.route('/api/incident', methods=['POST'])
@admin_required
def create_incident():
    data = request.form
    try:
        incident = Incident(
            incident_type=data['incident_type'],
            description=data['description'],
            checkpoint_id=data.get('checkpoint_id'),
            status=True
        )
        db.session.add(incident)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Инцидент создан'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 400

# === Переключение статуса инцидента ===
@admin_bp.route('/api/incident/<int:inc_id>/toggle', methods=['POST'])
@admin_required
def toggle_incident(inc_id):
    incident = Incident.query.get(inc_id)
    if not incident:
        return jsonify({'success': False, 'message': 'Инцидент не найден'}), 404
    incident.status = not incident.status
    db.session.commit()
    action = "открыт" if incident.status else "закрыт"
    return jsonify({'success': True, 'message': f'Инцидент {action}'})
