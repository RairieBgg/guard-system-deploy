from flask import Blueprint, render_template, jsonify, request, flash, redirect, url_for
from ..models import db, Pass, PersonEntry, Incident, Employee, Checkpoint, User, Visitor
from datetime import datetime
from flask_login import login_required, current_user

# В начале файла, после импортов
last_scan_result = None

guard_bp = Blueprint('guard', __name__)

def guard_required(f):
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.role != 'guard':
            return jsonify({'error': 'Access denied'}), 403
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@guard_bp.route('/incidents')
@login_required
def incidents():
    incidents = Incident.query \
        .join(Checkpoint, Incident.checkpoint_id == Checkpoint.id_checkpoint, isouter=True) \
        .order_by(Incident.incident_time.desc()) \
        .all()
    return render_template('guard/incidents.html', incidents=incidents)

@guard_bp.route('/get-pass-info')
@login_required
def get_pass_info():
    if current_user.role != 'guard':
        flash('Доступ запрещён')
        return redirect(url_for('index'))
    return render_template('guard/guard.html')

# === API: проверка пропуска по NFC UID ===
@guard_bp.route('/api/nfc-scan', methods=['POST'])
def api_nfc_scan():
    global last_scan_result

    data = request.get_json() or request.form
    nfc_uid = data.get('nfc_id')

    if not nfc_uid:
        last_scan_result = {
            'status': 'error',
            'reason': 'NFC ID не указан'
        }
        return jsonify(last_scan_result), 400

    pass_obj = Pass.query.filter_by(nfc_uid=nfc_uid).first()

    if not pass_obj:
        last_scan_result = {
            'status': 'denied',
            'reason': 'ПРОПУСК НЕ НАЙДЕН'
        }
        return jsonify(last_scan_result), 403

    if not pass_obj.status:
        last_scan_result = {
            'status': 'denied',
            'reason': 'ПРОПУСК ЗАБЛОКИРОВАН'
        }
        return jsonify(last_scan_result), 403

    if pass_obj.expiry_date < datetime.utcnow().date():
        last_scan_result = {
            'status': 'denied',
            'reason': 'ПРОПУСК ПРОСРОЧЕН'
        }
        return jsonify(last_scan_result), 403

    # === Пропуск валиден → разрешаем доступ
    employee_name = None
    if pass_obj.employee_id:
        employee = Employee.query.get(pass_obj.employee_id)
        if employee:
            employee_name = employee.fio
    elif pass_obj.visitor_id:
        visitor = Visitor.query.get(pass_obj.visitor_id)
        if visitor:
            employee_name = visitor.fio

    last_scan_result = {
        'status': 'allowed',
        'employee_name': employee_name or 'Неизвестно',
        'pass_type': pass_obj.pass_type,
        'valid_until': pass_obj.expiry_date.strftime('%d.%m.%Y'),
        'access_level': pass_obj.access_level,
        'nfc_id': nfc_uid
    }

    return jsonify(last_scan_result)

@guard_bp.route('/api/last-scan', methods=['GET'])
@login_required
def api_last_scan():
    global last_scan_result
    return jsonify(last_scan_result or {})

@guard_bp.route('/api/clear-scan', methods=['POST'])
@login_required
def api_clear_scan():
    global last_scan_result
    last_scan_result = None
    return jsonify({'success': True})

# === Фиксация прохода: запись в PersonEntry ===
@guard_bp.route('/guard/log-access', methods=['POST'])
@login_required
def log_access():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'No data'}), 400

    nfc_id = data.get('nfc_id')
    pass_obj = Pass.query.filter_by(nfc_uid=nfc_id).first()

    checkpoint_id = current_user.guard_checkpoint_id
    if not checkpoint_id:
        return jsonify({'success': False, 'error': 'No checkpoint assigned'}), 400

    # Даже если пропуск не найден — можно пропустить вручную
    if pass_obj:
        pass_id = pass_obj.id_pass
    else:
        # Вместо 'OVERRIDE' — создадим временную запись в Pass? Или просто None
        pass_id = None

    entry = PersonEntry(
        entry_time=datetime.utcnow(),
        direction=True,
        pass_id=pass_id or 'OVERRIDE',  # или создать dummy pass
        checkpoint_id=checkpoint_id
    )
    db.session.add(entry)
    db.session.commit()

    return jsonify({'success': True})

@guard_bp.route('/guard/log-incident', methods=['POST'])
@login_required
def log_incident():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400

    description = data.get('description')
    reason = data.get('reason', 'Неизвестно')
    nfc_id = data.get('nfc_id')

    # Предположим, что checkpoint_id привязан к пользователю (например, через профиль)
    checkpoint_id = current_user.guard_checkpoint_id  # или из сессии

    if not checkpoint_id:
        return jsonify({'success': False, 'error': 'Checkpoint not assigned'}), 400

    if not description:
        return jsonify({'success': False, 'error': 'Description is required'}), 400

    # Опционально: найти pass_id, если известен NFC
    entry_id = None
    pass_obj = None
    if nfc_id:
        pass_obj = Pass.query.filter_by(nfc_uid=nfc_id).first()
        if pass_obj:
            # Создаём запись попытки входа
            entry = PersonEntry(
                entry_time=datetime.utcnow(),
                direction=False,
                pass_id=pass_obj.id_pass,
                checkpoint_id=checkpoint_id
            )
            db.session.add(entry)
            db.session.flush()
            entry_id = entry.id_entry

    # Создаём инцидент
    incident = Incident(
        incident_type='access_denied',
        description=f"Причина: {reason}\n\nОписание: {description}",
        status=True,
        checkpoint_id=checkpoint_id,
        entry_id=entry_id,
        vehicle_entry_id=None
    )
    db.session.add(incident)
    db.session.commit()

    return jsonify({'success': True})
