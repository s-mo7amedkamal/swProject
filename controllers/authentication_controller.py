from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from models.user import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/", methods=["GET"])
@auth_bp.route("/auth", methods=["GET"])
def auth_page():
    if session.get("user_id"):
        return redirect(url_for("project.projects_page"))
    return render_template("authentication.html")


@auth_bp.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    user = User.login(username, password)
    if not user:
        flash("Incorrect username or password", "error")
        return render_template("authentication.html"), 401

    session["user_id"] = user["user_id"]
    session["username"] = user["username"]
    return redirect(url_for("project.projects_page"))


@auth_bp.route("/register", methods=["POST"])
def sign_in():
    google_email = request.form.get("google_email", "")
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    ok, message, user = User.sign_in(google_email, username, password)
    if not ok or not user:
        flash(message, "error")
        return render_template("authentication.html"), 400

    session["user_id"] = user["user_id"]
    session["username"] = user["username"]
    flash(message, "success")
    return redirect(url_for("project.projects_page"))


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("auth.auth_page"))