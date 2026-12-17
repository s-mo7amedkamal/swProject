from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from models.chat import ChatMessage
from models.notification import Notification
from models.project import Project
from models.team_members import TeamMember

chat_bp = Blueprint("chat", __name__, url_prefix="/chat")


def _resolve_project_id(user_id):
    raw_pid = (
        request.args.get("project_id")
        or request.form.get("project_id")
        or session.get("current_project_id")
    )
    if raw_pid:
        try:
            pid = int(raw_pid)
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


@chat_bp.route("/", methods=["GET"])
def chat_page():
    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    user_id = session["user_id"]
    projects = Project.list_by_user(user_id)
    project_id = _resolve_project_id(user_id)
    project = Project.get_by_id(project_id) if project_id else None
    messages = ChatMessage.get_by_project(project_id) if project_id else []

    return render_template(
        "chat.html",
        project=project,
        projects=projects,
        messages=messages,
    )


@chat_bp.route("/send", methods=["POST"])
def send_message():
    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    user_id = session["user_id"]
    project_id = _resolve_project_id(user_id)
    if not project_id:
        flash("Create or join a project first to use chat.", "error")
        return redirect(url_for("project.projects_page"))

    content = request.form.get("content", "").strip()
    if not content:
        flash("Message cannot be empty.", "error")
        return redirect(url_for("chat.chat_page", project_id=project_id))

    ChatMessage.add_message(project_id, user_id, content)

    project = Project.get_by_id(project_id)
    sender = session.get("username", "A teammate")
    members = TeamMember.list_members_for_project(project_id)
    for member in members:
        if member["user_id"] != user_id:
            Notification.create(
                member["user_id"],
                f"New chat message from {sender} in {project['name']}.",
            )

    return redirect(url_for("chat.chat_page", project_id=project_id))