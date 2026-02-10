from flask import Flask, redirect, url_for
from flask_login import LoginManager, current_user
from config import Config
from models import db, User
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp
from routes.guard_routes import guard_bp
from routes.employee_routes import employee_bp
import os
def create_app():
    app = Flask(__name__)

    # временный SECRET_KEY
    if not app.config.get('SECRET_KEY'):
        app.config['SECRET_KEY'] = 'temp-secret-key-for-coursework'

    app.config.from_object(Config)

    db.init_app(app)
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Регистрация blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(guard_bp, url_prefix='/guard')
    app.register_blueprint(employee_bp, url_prefix='/employee')

    # === Главная страница ===
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            if current_user.role == 'admin':
                return redirect(url_for('admin.generate_report'))  # или другая целевая страница
            elif current_user.role == 'guard':
                return redirect(url_for('guard.get_pass_info'))
            elif current_user.role == 'employee':
                return redirect(url_for('employee.request_guest_pass'))
        return redirect(url_for('auth.login'))

    return app

app = create_app()

if __name__ == '__main__':
    app = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=5000)