from flask import Flask, send_from_directory
from database import engine
from models import Base
from routes.auth_routes import auth_bp
from routes.file_routes import file_bp
from pathlib import Path


def create_app():
    app = Flask(__name__)

    # register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(file_bp)

    # create tables
    Base.metadata.create_all(engine)

    FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"

    @app.route("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.route("/<path:filename>")
    def serve_frontend(filename):
        return send_from_directory(FRONTEND_DIR, filename)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
