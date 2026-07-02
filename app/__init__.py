from flask import Flask
from config import Config
from app.extensions import db, migrate, login_manager


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)

    login_manager.init_app(app)
    login_manager.login_view = 'main.login'
    login_manager.login_message = 'Por favor inicia sesión para acceder a esta página.'

    from app.routes.main import main_bp
    from app.routes.equipos import equipos_bp
    from app.routes.partidos import partidos_bp
    from app.routes.contabilidad import contabilidad_bp
    from app.routes.configuracion import configuracion_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(equipos_bp, url_prefix="/equipos")
    app.register_blueprint(partidos_bp, url_prefix="/partidos")
    app.register_blueprint(contabilidad_bp, url_prefix="/contabilidad")
    app.register_blueprint(configuracion_bp, url_prefix="/configuracion")

    return app
