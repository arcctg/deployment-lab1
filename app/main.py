from flask import Flask, g

from app.config import load_config
from app.models import Db
from app.routes.notes import notes_bp
from app.routes.health import health_bp
from app.routes.root import root_bp


def create_app():
    config = load_config()
    app = Flask(__name__)
    app.config["CONFIG"] = config
    app.config["DB"] = Db(config)
    app.register_blueprint(notes_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(root_bp)

    @app.before_request
    def before_request():
        g.db = app.config["DB"]

    return app


def main():
    app = create_app()
    config = app.config["CONFIG"]
    app.run(host=config.host, port=config.port)


application = create_app()

if __name__ == "__main__":
    main()
