import os
from dotenv import load_dotenv
from datetime import timedelta

load_dotenv()  # Загружаем переменные окружения из .env файла

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///app.db'  # Fallback на SQLite для простоты
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Медиа файлы
    MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'static', 'uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'mov', 'avi',
                          'mkv'}
    SERVE_MEDIA_URL = '/media/'

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

# Выбор конфигурации в зависимости от среды
if os.environ.get('FLASK_ENV') == 'production':
    config = ProductionConfig
else:
    config = DevelopmentConfig