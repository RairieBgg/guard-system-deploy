from flask import Blueprint, request, jsonify, render_template, redirect, url_for
from flask_login import login_user, logout_user
from ..models import User, db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    # POST: обработка входа
    username = request.form.get('username')
    password = request.form.get('password')

    user = User.query.filter_by(username=username).first()
    if user and user.password == password:
        login_user(user)
        if user.role == 'admin':
            return redirect(url_for('admin.admin_dashboard'))
        elif user.role == 'guard':
            return redirect(url_for('guard.get_pass_info'))
        elif user.role == 'employee':
            return redirect(url_for('employee.request_guest_pass'))
        return redirect('/')

    return render_template('login.html', error='Неверный логин или пароль'), 401

@auth_bp.route('/logout', methods=['GET','POST'])
def logout():
    logout_user()
    return redirect(url_for('auth.login'))