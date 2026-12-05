from flask import Blueprint, render_template, request, redirect
from repositories.repository_factory import RepositoryFactory

task_bp = Blueprint("task", __name__, url_prefix="/tasks")

TEAM_MEMBERS = [
    "Ali Sherif",
    "Sara Sameh",
    "Omar Moursy",
    "Mohamed Medhat",
]


@task_bp.route("/create", methods=["GET", "POST"])
def create_task():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        due_date = request.form.get("due_date", "").strip()
        status = request.form.get("status", "To Do")
        assigned_to = request.form.get("assigned_to", "")
        files_enabled = "files_enabled" in request.form
        is_completed = "is_completed" in request.form

        repo = RepositoryFactory.get_repository("task")
        repo.add_task(
            title,
            description,
            due_date,
            status,
            assigned_to,
            files_enabled,
            is_completed,
        )
        return redirect("/board/")

    return render_template("task.html", task=None, members=TEAM_MEMBERS)


@task_bp.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    repo = RepositoryFactory.get_repository("task")
    task = repo.get_by_id(task_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        due_date = request.form.get("due_date", "").strip()
        status = request.form.get("status", "To Do")
        assigned_to = request.form.get("assigned_to", "")
        files_enabled = "files_enabled" in request.form
        is_completed = "is_completed" in request.form

        repo.update_task(
            task_id,
            title,
            description,
            due_date,
            status,
            assigned_to,
            files_enabled,
            is_completed,
        )
        return redirect("/board/")

    return render_template("task.html", task=task, members=TEAM_MEMBERS)
