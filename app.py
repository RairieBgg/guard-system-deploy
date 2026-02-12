from flask import Flask, redirect, url_for
from flask_login import LoginManager, current_user
import os
from .config import Config
from .models import db, User
from .routes.auth_routes import auth_bp
from .routes.admin_routes import admin_bp
from .routes.guard_routes import guard_bp
from .routes.employee_routes import employee_bp
from flask_cors import CORS

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    CORS(app)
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
                return redirect(url_for('admin.admin_dashboard'))
            elif current_user.role == 'guard':
                return redirect(url_for('guard.get_pass_info'))
            elif current_user.role == 'employee':
                return redirect(url_for('employee.dashboard'))
        return redirect(url_for('auth.login'))

    # === Обработка ошибок ===
    @app.errorhandler(404)
    def not_found(e):
        return 'Страница не найдена', 404

    @app.errorhandler(500)
    def internal_error(e):
        db.session.rollback()
        return 'Ошибка сервера', 500

    return app


if __name__ == '__main__':
    app = create_app()
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug_mode, host='0.0.0.0', port=5000)