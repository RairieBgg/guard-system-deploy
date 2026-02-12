from flask import Blueprint, render_template, jsonify, request, flash, redirect, url_for
from ..models import db, Pass, Employee, GuestRequest, PersonEntry, User
from datetime import datetime
from flask_login import login_required, current_user

employee_bp = Blueprint('employee', __name__)


@employee_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'employee':
        flash('Доступ запрещён')
        return redirect(url_for('index'))
    return render_template('employee/dashboard.html')


# === API: Мои проходы ===
@employee_bp.route('/api/entries')
@login_required
def api_entries():
    entries = []
    try:
        pass_obj = Pass.query.filter_by(employee_id=current_user.employee_id).first()
        if pass_obj:
            entries = PersonEntry.query.filter_by(pass_id=pass_obj.id_pass)\
                .order_by(PersonEntry.entry_time.desc()).limit(50).all()

        return jsonify([{
            'entry_time': e.entry_time.isoformat(),
            'direction': e.direction,
            'checkpoint_location': 'КПП-1'  # можно добавить связь с Checkpoint
        } for e in entries])
    except Exception as ex:
        print("Ошибка загрузки проходов:", ex)
        return jsonify([]), 500


# === Заявка на гостевой пропуск ===
@employee_bp.route('/request-guest-pass', methods=['POST'])
@login_required
def submit_guest_pass():
    data = request.get_json()

    # Валидация
    required = ['fio', 'document', 'purpose', 'visit_time', 'expiry_date']
    for field in required:
        if not data.get(field) or not str(data[field]).strip():
            return jsonify({'success': False, 'message': f'Заполните поле: {field}'}), 400

    try:
        guest_request = GuestRequest(
            visit_fio=data['fio'].strip(),
            visit_document=data['document'].strip(),
            purpose=data['purpose'].strip(),
            employee_id=current_user.employee_id,
            status=False
        )
        db.session.add(guest_request)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Ошибка сохранения'}), 500


# === Подача данных на пропуск (отдельный маршрут!) ===
@employee_bp.route('/submit-profile-request', methods=['POST'])
@login_required
def submit_profile_request():
    data = request.get_json()

    required = ['fio', 'position', 'department']
    for field in required:
        if not data.get(field) or not str(data[field]).strip():
            return jsonify({'success': False, 'message': f'Заполните поле: {field}'}), 400

    # Здесь должна быть отдельная логика (например, создание ProfileRequest)
    # Пока просто логируем
    print(f"Заявка на пропуск от {data['fio']} (должность: {data['position']})")
    return jsonify({'success': True})