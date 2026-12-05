from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from models.project import Project
from models.task import Task

board_bp = Blueprint("board", __name__, url_prefix="/board")


def _resolve_project_id(user_id):
    raw_project_id = request.args.get("project_id") or request.form.get("project_id") or session.get("current_project_id")
    if raw_project_id:
        try:
            pid = int(raw_project_id)
            if Project.user_has_access(pid, user_id):
                session["current_project_id"] = pid
                return pid
        except (TypeError, ValueError):
            pass

    user_projects = Project.list_by_user(user_id)
    if user_projects:
        pid = user_projects[0]["project_id"]
        session["current_project_id"] = pid
        return pid

    return None


@board_bp.route("/")
def show_board():
    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    user_id = session["user_id"]
    project_id = _resolve_project_id(user_id)
    if not project_id:
        flash("Create or join a project first to view its Kanban board.", "error")
        return redirect(url_for("project.projects_page"))

    project = Project.get_by_id(project_id)
    is_admin = bool(project and project.get("admin_id") == user_id)

    tasks = Task.get_all_by_project(project_id)
    todo_tasks = [t for t in tasks if t.status == "To Do"]
    in_progress_tasks = [t for t in tasks if t.status == "In Progress"]
    done_tasks = [t for t in tasks if t.status == "Done"]

    return render_template(
        "kanban_management_board.html",
        project=project,
        is_admin=is_admin,
        todo_tasks=todo_tasks,
        in_progress_tasks=in_progress_tasks,
        done_tasks=done_tasks,
    )


@board_bp.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id):
    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    user_id = session["user_id"]
    project_id = _resolve_project_id(user_id)
    if not project_id:
        flash("No active project selected.", "error")
        return redirect(url_for("project.projects_page"))

    project = Project.get_by_id(project_id)
    if not project or project.get("admin_id") != user_id:
        flash("Only the project admin can update task completion.", "error")
        return redirect(url_for("board.show_board", project_id=project_id))

    is_completed = "is_completed" in request.form
    Task.toggle_complete(task_id, is_completed, project_id=project_id)
    return redirect(url_for("board.show_board", project_id=project_id))