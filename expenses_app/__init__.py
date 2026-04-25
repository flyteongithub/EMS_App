import os
from flask import Flask

from . import db
from .config import DevConfig


def create_app(config_class=DevConfig):
    """Application factory. Builds and configures the Flask app."""
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object(config_class)

    # make sure the instance folder exists for the sqlite file
    os.makedirs("instance", exist_ok=True)

    db.init_app(app)
    db.init_db(app)

    from .api.expenses import api_bp
    from .web.routes import web_bp
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(web_bp)

    return app
