import os
from flask import Flask
from controllers.authentication_controller import auth_bp
from controllers.poject_controller import project_bp


def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-in-production")
    app.register_blueprint(auth_bp)
    app.register_blueprint(project_bp)
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)