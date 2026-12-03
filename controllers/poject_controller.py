from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from models.project import Project

project_bp = Blueprint("project", __name__)


@project_bp.route("/projects", methods=["GET"])
def projects_page():
    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    user_projects = Project.list_by_user(session["user_id"])
    return render_template(
        "project_management.html",
        username=session.get("username"),
        projects=user_projects,
    )


@project_bp.route("/projects/create", methods=["POST"])
def create_project():
    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    name = request.form.get("name", "")
    description = request.form.get("description", "")

    ok, message, _project = Project.create_project(
        admin_id=session["user_id"],
        name=name,
        description=description,
    )
    if not ok:
        flash(message, "error")
    else:
        flash(message, "success")

    return redirect(url_for("project.projects_page"))