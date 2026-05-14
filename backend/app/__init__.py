import os
from urllib.parse import quote_plus

import pymysql
from dotenv import load_dotenv
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.pool import StaticPool

db = SQLAlchemy()
jwt = JWTManager()


def _resolve_path(base_dir: str, value: str) -> str:
    if os.path.isabs(value):
        return value
    return os.path.abspath(os.path.join(base_dir, value))


def _normalize_database_url(base_dir: str, database_url: str) -> str:
    if not database_url or database_url == 'sqlite://':
        return database_url

    sqlite_prefix = 'sqlite:///'
    if database_url.startswith(sqlite_prefix) and not database_url.startswith('sqlite:////'):
        raw_path = database_url[len(sqlite_prefix):]
        if raw_path and raw_path != ':memory:' and not os.path.isabs(raw_path):
            return f"sqlite:///{_resolve_path(base_dir, raw_path).replace(os.sep, '/')}"

    return database_url


def _build_database_uri(base_dir: str):
    database_url = os.getenv('DATABASE_URL', '').strip()
    if database_url:
        return _normalize_database_url(base_dir, database_url), 'custom'

    if os.getenv('FORCE_SQLITE', 'false').lower() == 'true':
        return 'sqlite://', 'sqlite-memory'

    mysql_host = os.getenv('MYSQL_HOST', '127.0.0.1')
    mysql_port = int(os.getenv('MYSQL_PORT', '3306'))
    mysql_user = os.getenv('MYSQL_USER', 'root')
    mysql_password = os.getenv('MYSQL_PASSWORD', '123456')
    mysql_db = os.getenv('MYSQL_DB', 'mask_detection_system')
    mysql_uri = (
        "mysql+pymysql://"
        f"{quote_plus(mysql_user)}:{quote_plus(mysql_password)}"
        f"@{mysql_host}:{mysql_port}/{quote_plus(mysql_db)}?charset=utf8mb4"
    )

    try:
        connection = pymysql.connect(
            host=mysql_host,
            port=mysql_port,
            user=mysql_user,
            password=mysql_password,
            database=mysql_db,
            connect_timeout=2,
        )
        connection.close()
        return mysql_uri, 'mysql'
    except Exception:
        return 'sqlite://', 'sqlite-memory-fallback'


def _ensure_default_admin(user_model):
    admin = user_model.query.filter_by(username='admin').first()
    if admin:
        return

    admin = user_model(username='admin', nickname='系统管理员', role='admin')
    admin.set_password('Admin123')
    db.session.add(admin)
    db.session.commit()


def create_app():
    app = Flask(__name__)
    base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    frontend_dist_dir = os.path.abspath(os.path.join(base_dir, '..', 'frontend', 'dist'))
    load_dotenv(os.path.join(base_dir, '.env'))

    yolo_config_dir = os.path.join(base_dir, '.yolo-config')
    os.makedirs(yolo_config_dir, exist_ok=True)
    os.environ.setdefault('YOLO_CONFIG_DIR', yolo_config_dir)

    database_uri, database_backend = _build_database_uri(base_dir)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_uri
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['DATABASE_BACKEND'] = database_backend
    if database_uri == 'sqlite://':
        app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
            'connect_args': {'check_same_thread': False},
            'poolclass': StaticPool,
        }
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'mask_detection_secret_key_2026')
    app.config['HOST'] = os.getenv('HOST', '127.0.0.1')
    app.config['PORT'] = int(os.getenv('PORT', '5000'))
    app.config['MODEL_PATH'] = _resolve_path(base_dir, os.getenv('MODEL_PATH', './best.pt'))
    app.config['UPLOAD_DIR'] = _resolve_path(base_dir, os.getenv('UPLOAD_DIR', './app/static/uploads'))
    app.config['RESULT_DIR'] = _resolve_path(base_dir, os.getenv('RESULT_DIR', './app/static/results'))
    app.config['CAMERA_INDEX'] = int(os.getenv('CAMERA_INDEX', '0'))
    app.config['SAVE_VIOLATION_SNAPSHOT'] = os.getenv('SAVE_VIOLATION_SNAPSHOT', 'true').lower() == 'true'
    app.config['CONFIDENCE'] = float(os.getenv('CONFIDENCE', '0.25'))
    app.config['REALTIME_ALERT_COOLDOWN_SECONDS'] = float(os.getenv('REALTIME_ALERT_COOLDOWN_SECONDS', '5'))
    app.config['REALTIME_RESULT_JPEG_QUALITY'] = int(os.getenv('REALTIME_RESULT_JPEG_QUALITY', '75'))
    app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024
    app.config['FRONTEND_DIST_DIR'] = frontend_dist_dir

    os.makedirs(app.config['UPLOAD_DIR'], exist_ok=True)
    os.makedirs(app.config['RESULT_DIR'], exist_ok=True)

    CORS(app, resources={r"/api/*": {"origins": "*"}})
    db.init_app(app)
    jwt.init_app(app)

    from app.routes.alert_routes import alert_bp
    from app.routes.assistant import assistant_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.dashboard_routes import dashboard_bp
    from app.routes.detect_routes import detect_bp
    from app.routes.device_routes import device_bp
    from app.routes.record_routes import record_bp
    from app.models.alert_log import AlertLog
    from app.models.assistant_log import AssistantLog
    from app.models.detection_record import DetectionRecord
    from app.models.device import Device
    from app.models.system_setting import SystemSetting
    from app.models.user import User

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(detect_bp, url_prefix='/api/detect')
    app.register_blueprint(record_bp, url_prefix='/api/records')
    app.register_blueprint(alert_bp, url_prefix='/api/alerts')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(device_bp, url_prefix='/api/devices')
    app.register_blueprint(assistant_bp, url_prefix='/api/assistant')

    @app.get('/api/health')
    def health():
        return {
            'code': 200,
            'message': '服务运行正常',
            'data': {
                'database_backend': app.config['DATABASE_BACKEND'],
                'model_exists': os.path.exists(app.config['MODEL_PATH']),
                'model_path': app.config['MODEL_PATH'],
            },
        }

    @app.get('/static/<path:filename>')
    def serve_static(filename):
        static_root = os.path.join(app.root_path, 'static')
        return send_from_directory(static_root, filename)

    def _frontend_index_exists():
        index_path = os.path.join(app.config['FRONTEND_DIST_DIR'], 'index.html')
        return os.path.exists(index_path)

    @app.get('/')
    def serve_index():
        if _frontend_index_exists():
            return send_from_directory(app.config['FRONTEND_DIST_DIR'], 'index.html')

        return jsonify(
            {
                'code': 200,
                'message': 'backend is running',
                'data': {
                    'api_health': '/api/health',
                    'frontend_dev_url': 'http://127.0.0.1:5173',
                    'frontend_build_hint': 'Run `npm run build` in the frontend directory to serve the SPA from Flask.',
                },
            }
        )

    @app.get('/<path:filename>')
    def serve_frontend_assets(filename):
        if filename.startswith('api/') or filename.startswith('static/'):
            return {'code': 404, 'message': 'Not Found'}, 404

        dist_dir = app.config['FRONTEND_DIST_DIR']
        asset_path = os.path.join(dist_dir, filename)
        if os.path.isfile(asset_path):
            return send_from_directory(dist_dir, filename)

        if _frontend_index_exists():
            return send_from_directory(dist_dir, 'index.html')

        return {'code': 404, 'message': 'Not Found'}, 404

    with app.app_context():
        db.create_all()
        _ensure_default_admin(User)

    return app
