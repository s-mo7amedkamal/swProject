import os
from flask import Flask, redirect, session, url_for
from config import config_map
from db import init_db
from controllers.authentication_controller import auth_bp
from controllers.poject_controller import project_bp
from controllers.board_controller import board_bp
from controllers.task_controller import task_bp
from controllers.chat_controller import chat_bp
from controllers.notification_controller import notification_bp
from models.notification import Notification


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__)
    cfg = config_map.get(config_name, config_map["development"])
    app.config.from_object(cfg)
    app.secret_key = app.config["SECRET_KEY"]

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
            return {"unread_notifications": Notification.count_unread(user_id)}
        except Exception:
            return {"unread_notifications": 0}

    @app.route("/")
    def home():
        return redirect(url_for("auth.auth_page"))

    if not app.config.get("TESTING"):
        try:
            init_db()
        except Exception as exc:
            app.logger.warning("MSSQL init_db skipped or failed at import time: %s", exc)

    return app


app = create_app()

if __name__ == "__main__":
    init_db()
    app.run(debug=app.config["DEBUG"])