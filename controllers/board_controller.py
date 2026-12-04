from flask import Blueprint, render_template, request, redirect
from repositories.repository_factory import RepositoryFactory

board_bp = Blueprint("board", __name__, url_prefix="/board")


@board_bp.route("/")
def show_board():
    repo = RepositoryFactory.get_repository("task")
    tasks = repo.get_all()
    todo_tasks = [t for t in tasks if t.status == "To Do"]
    in_progress_tasks = [t for t in tasks if t.status == "In Progress"]
    done_tasks = [t for t in tasks if t.status == "Done"]
    return render_template(
        "kanban_management_board.html",
        todo_tasks=todo_tasks,
        in_progress_tasks=in_progress_tasks,
        done_tasks=done_tasks,
    )


@board_bp.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id):
    repo = RepositoryFactory.get_repository("task")
    is_completed = "is_completed" in request.form
    repo.toggle_complete(task_id, is_completed)
    return redirect("/board/")
