from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from ..models import Pass, Incident, PersonEntry, Employee, Visitor, db
from datetime import datetime

guard_bp = Blueprint('guard', __name__)

def guard_required(f):
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.role != 'guard':
            return jsonify({'error': 'Access denied: Guard only'}), 403
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@guard_bp.route('/get_pass_info', methods=['GET'])
@guard_required
def get_pass_info():
    pass_id = request.args.get('pass_id') or request.args.get('nfc_uid')
    if not pass_id:
        return jsonify({'error': 'Pass ID or NFC UID required'}), 400

    pass_obj = Pass.query.filter((Pass.id_pass == pass_id) | (Pass.nfc_uid == pass_id)).first()
    if not pass_obj:
        return jsonify({'error': 'Pass not found'}), 404

    owner = None
    owner_type = None
    if pass_obj.employee_id:
        owner = Employee.query.get(pass_obj.employee_id)
        owner_type = 'employee'
    elif pass_obj.visitor_id:
        owner = Visitor.query.get(pass_obj.visitor_id)
        owner_type = 'visitor'

    if not owner:
        return jsonify({'error': 'No owner associated'}), 404

    info = {
        'fio': owner.fio,
        'photo_path': owner.photo_path if owner_type == 'employee' else None,
        'status': pass_obj.status,
        'access_level': pass_obj.access_level,
        'pass_type': pass_obj.pass_type
    }
    return jsonify(info)

@guard_bp.route('/register_entry', methods=['POST'])
@guard_required
def register_entry():
    data = request.json
    if not data or not data.get('pass_id') or not data.get('checkpoint_id'):
        return jsonify({'error': 'Pass ID and checkpoint ID required'}), 400

    pass_id = data['pass_id']
    checkpoint_id = data['checkpoint_id']
    pass_obj = Pass.query.get(pass_id)
    if not pass_obj or not pass_obj.status:
        incident = Incident(
            incident_time=datetime.utcnow(),
            incident_type='invalid_pass',
            description='Attempt with invalid or blocked pass',
            status=True,
            checkpoint_id=checkpoint_id
        )
        db.session.add(incident)
        db.session.commit()
        return jsonify({'error': 'Invalid or blocked pass', 'incident_id': incident.id_incident}), 403

    entry = PersonEntry(
        entry_time=datetime.utcnow(),
        direction=True,
        pass_id=pass_id,
        checkpoint_id=checkpoint_id
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify({'message': 'Entry registered', 'entry_id': entry.id_entry})

@guard_bp.route('/fix_incident', methods=['POST'])
@guard_required
def fix_incident():
    data = request.json
    if not data or not data.get('incident_type') or not data.get('description'):
        return jsonify({'error': 'Incident type and description required'}), 400

    incident = Incident(
        incident_time=datetime.utcnow(),
        incident_type=data['incident_type'],
        description=data['description'],
        status=True,
        checkpoint_id=data.get('checkpoint_id')
    )
    db.session.add(incident)
    db.session.commit()
    return jsonify({'message': 'Incident recorded', 'id_incident': incident.id_incident})