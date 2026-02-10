from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from ..models import GuestRequest, Employee, Pass, PersonEntry, db
from datetime import datetime

employee_bp = Blueprint('employee', __name__)

def employee_required(f):
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.role != 'employee':
            return jsonify({'error': 'Access denied: Employee only'}), 403
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@employee_bp.route('/request_guest_pass', methods=['POST'])
@employee_required
def request_guest_pass():
    data = request.json
    if not data or not data.get('visit_fio') or not data.get('visit_document') or not data.get('purpose'):
        return jsonify({'error': 'Missing required fields'}), 400

    req = GuestRequest(
        visit_fio=data['visit_fio'],
        visit_document=data['visit_document'],
        request_date=datetime.utcnow().date(),
        purpose=data['purpose'],
        employee_id=current_user.employee_id  # Исправлено: используем employee_id
    )
    db.session.add(req)
    db.session.commit()
    return jsonify({'message': 'Guest request submitted', 'id_request': req.id_request})

@employee_bp.route('/provide_personal_data', methods=['PUT'])
@employee_required
def provide_personal_data():
    data = request.json
    employee_id = data.get('employee_id', current_user.employee_id)
    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404
    employee.phone = data.get('phone', employee.phone)
    employee.email = data.get('email', employee.email)
    employee.photo_path = data.get('photo_path', employee.photo_path)
    db.session.commit()
    return jsonify({'message': 'Personal data updated'})

@employee_bp.route('/pass_through', methods=['POST'])
@employee_required
def pass_through():
    data = request.json
    if not data or not data.get('checkpoint_id'):
        return jsonify({'error': 'Checkpoint ID required'}), 400

    checkpoint_id = data['checkpoint_id']
    pass_obj = Pass.query.filter_by(employee_id=current_user.employee_id).first()
    if not pass_obj:
        return jsonify({'error': 'No pass found for this employee'}), 404
    if not pass_obj.status:
        return jsonify({'error': 'Pass is blocked'}), 403

    entry = PersonEntry(
        entry_time=datetime.utcnow(),
        direction=True,
        pass_id=pass_obj.id_pass,
        checkpoint_id=checkpoint_id
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify({'message': 'Pass through registered', 'entry_id': entry.id_entry})