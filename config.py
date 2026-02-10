import os


class Config:
    # SECRET_KEY будет браться из окружения
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-temp-secret-key-here'

    # PostgreSQL — локально
    SQLALCHEMY_DATABASE_URI = 'postgresql://postgres:2314@localhost/access_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

