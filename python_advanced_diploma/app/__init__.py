from flask import Flask, send_from_directory, abort
from flask_cors import CORS
from app.extensions import db, migrate
from app.config import Config
from app.routes.tweets import tweets_bp
from app.routes.follows import follows_bp
import os


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Инициализация расширений
    db.init_app(app)
    migrate.init_app(app, db)

    # Включение CORS для всех доменов
    CORS(app)

    # Регистрация Blueprint'ов (ДО фронтенд-маршрутов!)
    from app.routes.users import users_bp
    from app.routes.media import media_bp
    app.register_blueprint(users_bp, url_prefix='/api')
    app.register_blueprint(media_bp, url_prefix='/api')
    app.register_blueprint(tweets_bp, url_prefix='/api')
    app.register_blueprint(follows_bp, url_prefix='/api')

    # Health-check эндпоинт
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return {"status": "ok", "message": "Service is running"}, 200

    # Маршрут для раздачи медиа-файлов
    @app.route('/media/<path:filename>')
    def serve_media(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    # --- Фронтенд маршруты (ПОСЛЕ API маршрутов) ---
    FRONTEND_DIST_DIR = os.path.join(app.root_path, '..', 'frontend')

    # Маршрут для статических файлов фронтенда
    @app.route('/static-frontend/<path:path>')
    def serve_static_frontend(path):
        return send_from_directory(FRONTEND_DIST_DIR, path)

    # Дополнительные маршруты для Vue.js chunks
    @app.route('/css/<path:filename>')
    def serve_css(filename):
        return send_from_directory(os.path.join(FRONTEND_DIST_DIR, 'css'), filename)

    @app.route('/js/<path:filename>')
    def serve_js(filename):
        return send_from_directory(os.path.join(FRONTEND_DIST_DIR, 'js'), filename)

    @app.route('/favicon.ico')
    def serve_favicon():
        return send_from_directory(FRONTEND_DIST_DIR, 'favicon.ico')

    # Главный маршрут для фронтенда - ДОЛЖЕН БЫТЬ ПОСЛЕДНИМ!
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_frontend(path):
        # Если запрос начинается с /api, возвращаем 404
        if path.startswith('api/'):
            abort(404)  # API маршруты должны обрабатываться blueprint'ами
        return send_from_directory(FRONTEND_DIST_DIR, 'index.html')

    return app