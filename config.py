import os


class Config:
    # Берём DATABASE_URL из окружения (Render)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')

    # Если нет — упадём с ошибкой (лучше, чем использовать SQLite)
    if not SQLALCHEMY_DATABASE_URI:
        raise ValueError("Не задана переменная DATABASE_URL")

    # Исправляем postgres:// → postgresql://
    if SQLALCHEMY_DATABASE_URI.startswith('postgresql://'):
        # Уже правильно
        pass
    elif SQLALCHEMY_DATABASE_URI.startswith('postgres://'):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace('postgres://', 'postgresql://', 1)

    SQLALCHEMY_TRACK_MODIFICATIONS = False
