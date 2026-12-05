import os
from flask import Flask, redirect, url_for
from db import init_db
from controllers.authentication_controller import auth_bp
from controllers.poject_controller import project_bp
from controllers.board_controller import board_bp
from controllers.task_controller import task_bp


def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-in-production")

    app.register_blueprint(auth_bp)
    app.register_blueprint(project_bp)
    app.register_blueprint(board_bp)
    app.register_blueprint(task_bp)

    @app.route("/")
    def home():
        return redirect(url_for("auth.auth_page"))

    try:
        init_db()
    except Exception as exc:
        app.logger.warning("MSSQL init_db skipped or failed at import time: %s", exc)

    return app


app = create_app()

if __name__ == "__main__":
    init_db()
    app.run(debug=True)