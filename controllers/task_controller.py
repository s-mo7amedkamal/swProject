
from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from models.project import Project
from models.task import Task
from models.team_members import TeamMember


task_bp = Blueprint("task", __name__, url_prefix="/tasks")


def _is_project_admin(project, user_id):
    return bool(project and project.get("admin_id") == user_id)


def _get_authorized_project(user_id):
    raw_pid = (
        request.args.get("project_id")
        or request.form.get("project_id")
        or session.get("current_project_id")
    )

    if not raw_pid:
        user_projects = Project.list_by_user(user_id)

        if not user_projects:
            return None

        pid = user_projects[0]["project_id"]

    else:
        try:
            pid = int(raw_pid)
        except (TypeError, ValueError):
            return None

    if not Project.user_has_access(pid, user_id):
        return None

    session["current_project_id"] = pid

    return Project.get_by_id(pid)


# Feature 4: Create Task and Name It

@task_bp.route("/create", methods=["GET", "POST"])
def create_task():

    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    user_id = session["user_id"]

    project = _get_authorized_project(user_id)

    if not project:
        flash(
            "You must select a valid project you belong to before creating a task.",
            "error"
        )
        return redirect(url_for("project.projects_page"))

    if not _is_project_admin(project, user_id):
        flash("Only the project admin can create tasks.", "error")
        return redirect(
            url_for("board.show_board", project_id=project["project_id"])
        )

    members = TeamMember.list_members_for_project(project["project_id"])

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        due_date = request.form.get("due_date", "").strip()
        status = request.form.get("status", "To Do")
        assigned_to = request.form.get("assigned_to", "").strip()
        files_enabled = "files_enabled" in request.form
        is_completed = "is_completed" in request.form

        if not title:
            flash("Task title is required.", "error")

            return render_template(
                "task.html",
                project=project,
                task=None,
                members=members,
                task_files=[],
                is_admin=True
            )

        try:
            Task.add_task(
                project["project_id"],
                title,
                description,
                due_date,
                status,
                assigned_to,
                files_enabled,
                is_completed,
            )

        except ValueError as error:
            flash(str(error), "error")

            return render_template(
                "task.html",
                project=project,
                task=None,
                members=members,
                task_files=[],
                is_admin=True
            )

        flash("Task created successfully.", "success")

        return redirect(
            url_for("board.show_board", project_id=project["project_id"])
        )

    return render_template(
        "task.html",
        project=project,
        task=None,
        members=members,
        task_files=[],
        is_admin=True
    )


# Edit Task

@task_bp.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):

    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    user_id = session["user_id"]

    task = Task.get_by_id(task_id)

    if not task or not Project.user_has_access(task.project_id, user_id):
        flash("Task not found or access denied.", "error")
        return redirect(url_for("project.projects_page"))

    project = Project.get_by_id(task.project_id)

    is_admin = _is_project_admin(project, user_id)

    if not is_admin:
        flash("Only the project admin can edit tasks.", "error")
        return redirect(
            url_for("board.show_board", project_id=task.project_id)
        )

    members = TeamMember.list_members_for_project(project["project_id"])

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        due_date = request.form.get("due_date", "").strip()
        status = request.form.get("status", "To Do")
        assigned_to = request.form.get("assigned_to", "").strip()
        files_enabled = "files_enabled" in request.form
        is_completed = "is_completed" in request.form

        if not title:
            flash("Task title is required.", "error")

            return render_template(
                "task.html",
                project=project,
                task=task,
                members=members,
                task_files=[],
                is_admin=True
            )

        Task.update_task(
            task_id,
            project["project_id"],
            title,
            description,
            due_date,
            status,
            assigned_to,
            files_enabled,
            is_completed,
        )

        flash("Task updated successfully.", "success")

        return redirect(
            url_for("board.show_board", project_id=project["project_id"])
        )

    return render_template(
        "task.html",
        project=project,
        task=task,
        members=members,
        task_files=[],
        is_admin=is_admin
    )


# Feature 10: Delete a Certain Task

@task_bp.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):

    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    user_id = session["user_id"]

    task = Task.get_by_id(task_id)

    if not task or not Project.user_has_access(task.project_id, user_id):
        flash("Task not found or access denied.", "error")
        return redirect(url_for("project.projects_page"))

    project = Project.get_by_id(task.project_id)

    if not _is_project_admin(project, user_id):
        flash("Only the project admin can delete tasks.", "error")
        return redirect(
            url_for("board.show_board", project_id=task.project_id)
        )

    Task.delete_task(task_id, project["project_id"])

    flash("Task deleted successfully.", "success")

    return redirect(
        url_for("board.show_board", project_id=project["project_id"])
    )
