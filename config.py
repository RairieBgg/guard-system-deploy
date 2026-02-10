import os


class Config:
    # Берём DATABASE_URL из Render
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')

    # Исправляем старый формат postgres:// → postgresql://
    if SQLALCHEMY_DATABASE_URI.startswith('postgres://'):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace('postgres://', 'postgresql://', 1)

    SQLALCHEMY_TRACK_MODIFICATIONS = False
