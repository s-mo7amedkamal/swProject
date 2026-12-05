from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from db import execute, query_all, query_one
from models.project import Project

project_bp = Blueprint("project", __name__)


def _get_project_members(project_id):
    return query_all(
        """
        SELECT u.user_id, u.username, u.google_email, pm.role
        FROM dbo.project_members pm
        JOIN dbo.users u ON pm.user_id = u.user_id
        WHERE pm.project_id = ?
        ORDER BY CASE WHEN pm.role = 'Admin' THEN 0 ELSE 1 END, u.username
        """,
        (project_id,),
    )


@project_bp.route("/projects", methods=["GET"])
def projects_page():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.auth_page"))

    projects = Project.get_projects_for_user(user_id)
    for proj in projects:
        proj["is_admin"] = proj.get("admin_id") == user_id
        proj["members"] = _get_project_members(proj["project_id"])

    return render_template(
        "project_management.html",
        projects=projects,
        username=session.get("username"),
    )


@project_bp.route("/projects/create", methods=["POST"])
def create_project():
    user_id = session.get("user_id")
    if not user_id:
        flash("Your session expired or you are not signed in. Please sign in again.", "error")
        return redirect(url_for("auth.auth_page"))

    name = request.form.get("name", "")
    description = request.form.get("description", "")

    ok, message, _project = Project.create_project(
        admin_id=user_id,
        name=name,
        description=description,
    )
    flash(message, "success" if ok else "error")
    return redirect(url_for("project.projects_page"))


@project_bp.route("/projects/<int:project_id>/members/add", methods=["POST"])
def add_project_member(project_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.auth_page"))

    project = Project.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("project.projects_page"))

    if project.get("admin_id") != user_id:
        flash("Only the project admin can add members.", "error")
        return redirect(url_for("project.projects_page"))

    email = (request.form.get("email") or "").strip().lower()
    if not email:
        flash("Please enter a member email address.", "error")
        return redirect(url_for("project.projects_page"))

    target_user = query_one(
        """
        SELECT user_id, username, google_email
        FROM dbo.users
        WHERE LOWER(google_email) = ?
        """,
        (email,),
    )
    if not target_user:
        flash("No registered user found with that email.", "error")
        return redirect(url_for("project.projects_page"))

    existing_member = query_one(
        """
        SELECT member_id
        FROM dbo.project_members
        WHERE project_id = ? AND user_id = ?
        """,
        (project_id, target_user["user_id"]),
    )
    if existing_member:
        flash(f"{target_user['username']} is already a member of this project.", "info")
        return redirect(url_for("project.projects_page"))

    execute(
        """
        INSERT INTO dbo.project_members (project_id, user_id, role)
        VALUES (?, ?, 'Member')
        """,
        (project_id, target_user["user_id"]),
    )
    flash(f"Added {target_user['username']} to {project['name']}.", "success")
    return redirect(url_for("project.projects_page"))


@project_bp.route("/projects/<int:project_id>/delete", methods=["POST"])
def delete_project(project_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.auth_page"))

    ok, message = Project.delete_project(project_id, user_id)
    flash(message, "success" if ok else "error")
    return redirect(url_for("project.projects_page"))