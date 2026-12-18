
import os
from flask import Flask, redirect, url_for, session
from db import init_db

from controllers.authentication_controller import auth_bp
from controllers.poject_controller import project_bp
from controllers.board_controller import board_bp
from controllers.task_controller import task_bp
from controllers.chat_controller import chat_bp
from controllers.notification_controller import notification_bp

from models.notification import Notification


def create_app():
    app = Flask(__name__)

    app.secret_key = os.environ.get(
        "FLASK_SECRET_KEY",
        "dev-secret-change-in-production"
    )

    app.register_blueprint(auth_bp)
    app.register_blueprint(project_bp)
    app.register_blueprint(board_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(notification_bp)

    @app.context_processor
    def inject_unread_notifications():
        user_id = session.get("user_id")

        if not user_id:
            return {"unread_notifications": 0}

        try:
            return {
                "unread_notifications": Notification.count_unread(user_id)
            }
        except Exception as exc:
            app.logger.warning(
                "Could not load unread notifications: %s", exc
            )
            return {"unread_notifications": 0}

    @app.route("/")
    def home():
        return redirect(url_for("auth.auth_page"))

    try:
        init_db()
    except Exception as exc:
        app.logger.warning(
            "MSSQL init_db skipped or failed at import time: %s", exc
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
