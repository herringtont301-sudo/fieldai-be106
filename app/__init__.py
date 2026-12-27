from pathlib import Path

from dotenv import load_dotenv
from flask import Flask

from .extensions import db, migrate


env_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(env_path)


def create_app(config_name):
    from .config import CONFIG_CLASSES

    config_class = CONFIG_CLASSES.get(config_name)
    if config_class is None:
        raise ValueError(f"Unknown config name: {config_name!r}")

    app = Flask(__name__)
    app.config.from_object(config_class)
    if not app.config["SQLALCHEMY_DATABASE_URI"]:
        raise RuntimeError("DATABASE_URL is required for this configuration.")

    db.init_app(app)
    from . import models
    migrate.init_app(app, db)

    from .main import main_bp
    from .auth import auth_bp
    from .inspections import inspections_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(inspections_bp)

    from .errors import register_error_handlers

    register_error_handlers(app)

    return app