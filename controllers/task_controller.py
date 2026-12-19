import os
import uuid
from flask import Blueprint, current_app, flash, redirect, render_template, request, send_from_directory, session, url_for
from werkzeug.utils import secure_filename
from db import execute, query_all
from models.project import Project
from models.task import Task, Comment
from models.team_members import TeamMember


task_bp = Blueprint("task", __name__, url_prefix="/tasks")


def _is_project_admin(project, user_id):
    return bool(project and project.get("admin_id") == user_id)


def _get_upload_dir():
    upload_dir = os.path.join(current_app.root_path, "uploads", "tasks")
    os.makedirs(upload_dir, exist_ok=True)
    return upload_dir

#om
def get_task_files(task_id):
    return query_all(
        """
        SELECT tf.file_id, tf.task_id, tf.original_name,
               tf.stored_name, tf.uploaded_at,
               tf.uploaded_by,
               u.username AS uploaded_by_name
        FROM dbo.task_files tf
        JOIN dbo.user_account u ON tf.uploaded_by = u.user_id
        WHERE tf.task_id = ?
        """,
        (task_id,),
    )

#m
def _save_uploaded_files(task, task_id, user_id, files):
    saved_count = 0
    upload_dir = _get_upload_dir()

    for file in files:
        if file and file.filename:
            original_name = os.path.basename(file.filename)

            if task.is_valid_file(original_name):
                ext = original_name.rsplit(".", 1)[1].lower()
                stored_name = f"{uuid.uuid4()}.{ext}"

                file.save(os.path.join(upload_dir, stored_name))

                execute(
                    """
                    INSERT INTO dbo.task_files
                    (task_id, uploaded_by, original_name, stored_name)
                    VALUES (?, ?, ?, ?)
                    """,
                    (task_id, user_id, original_name, stored_name),
                )

                saved_count += 1

    return saved_count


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
        return redirect(url_for("board.show_board", project_id=project["project_id"]))

    members = TeamMember.list_members_for_project(project["project_id"])

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        due_date = request.form.get("due_date", "").strip()
        status = request.form.get("status", "To Do")
        assigned_to = request.form.get("assigned_to", "").strip()
        files_enabled = "files_enabled" in request.form
        is_completed = "is_completed" in request.form
        uploaded_files = request.files.getlist("task_files")
        has_files = any(f and f.filename for f in uploaded_files)

        if not title:
            flash("Task title is required.", "error")
            return render_template(
                "task.html",
                project=project,
                task=None,
                members=members,
                task_files=[],
                comments=[],
                is_admin=True,
            )

        try:
            new_task = Task.add_task(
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
                comments=[],
                is_admin=True,
            )

        if has_files:
            saved = _save_uploaded_files(new_task, new_task.task_id, user_id, uploaded_files)
            if saved:
                flash(f"Task created and {saved} file(s) uploaded.", "success")
                return redirect(url_for("board.show_board", project_id=project["project_id"]))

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
        comments=[],
        is_admin=True,
    )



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
    members = TeamMember.list_members_for_project(project["project_id"])
    task_files = _get_task_files(task_id)
    comments = Comment.get_by_task(task_id)

    if request.method == "POST":
        uploaded_files = request.files.getlist("task_files")
        has_files = any(f and f.filename for f in uploaded_files)

        if not is_admin:
            if not task.files_enabled:
                flash("File uploads are disabled for this task, and only the admin can edit tasks.", "error")
                return redirect(url_for("board.show_board", project_id=project["project_id"]))

            if not has_files:
                flash("Please choose at least one file to upload.", "error")
                return redirect(url_for("task.edit_task", task_id=task_id))

            saved = _save_uploaded_files(task, task_id, user_id, uploaded_files)
            if saved:
                flash(f"Uploaded {saved} file(s) to task.", "success")
            return redirect(url_for("task.edit_task", task_id=task_id))

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        due_date = request.form.get("due_date", "").strip()
        status = request.form.get("status", "To Do")
        assigned_to = request.form.get("assigned_to", "").strip()
        files_enabled = "files_enabled" in request.form
        is_completed = bool(task.is_completed)

        if not title:
           flash("Task title is required.", "error")
           return render_template(
              "task.html",
              project=project,
              task=task,
              members=members,
              task_files=task_files,
              comments=comments,
              is_admin=True,
              current_user_id=user_id,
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

        if has_files:
            saved = _save_uploaded_files(task, task_id, user_id, uploaded_files)
            if saved:
                flash(f"Task updated and {saved} file(s) uploaded.", "success")
                return redirect(url_for("board.show_board", project_id=project["project_id"]))

        flash("Task updated.", "success")
        return redirect(url_for("board.show_board", project_id=project["project_id"]))

    return render_template(
    "task.html",
    project=project,
    task=task,
    members=members,
    task_files=task_files,
    comments=comments,
    is_admin=is_admin,
    current_user_id=user_id,
)


@task_bp.route("/comment/<int:task_id>", methods=["POST"])
def add_comment(task_id):
    if "user_id" not in session:
        return redirect(url_for("auth.auth_page"))

    task = Task.get_by_id(task_id)

    if not task or not Project.user_has_access(task.project_id, session["user_id"]):
        return redirect(url_for("project.projects_page"))

    content = request.form.get("content", "").strip()

    if content:
        Comment.add_comment(task_id, content)
        flash("Comment added.", "success")

    return redirect(url_for("task.edit_task", task_id=task_id))


@task_bp.route("/files/<stored_name>", methods=["GET"])
def download_task_file(stored_name):
    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    safe_stored = secure_filename(stored_name)
    file_rows = query_all(
        """
        SELECT task_id, original_name, stored_name
        FROM dbo.task_files
        WHERE stored_name = ?
        """,
        (safe_stored,),
    )
    if not file_rows:
        flash("File not found.", "error")
        return redirect(url_for("project.projects_page"))

    record = file_rows[0]
    task = Task.get_by_id(record["task_id"])
    if not task or not Project.user_has_access(task.project_id, session["user_id"]):
        flash("Access denied.", "error")
        return redirect(url_for("project.projects_page"))

    return send_from_directory(
        _get_upload_dir(),
        record["stored_name"],
        as_attachment=True,
        download_name=record["original_name"],
    )

#m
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
        return redirect(url_for("board.show_board", project_id=project["project_id"]))

    existing_files = query_all(
        "SELECT stored_name FROM dbo.task_files WHERE task_id = ?",
        (task_id,),
    )
    upload_dir = _get_upload_dir()
    for f in existing_files:
        file_path = os.path.join(upload_dir, secure_filename(f["stored_name"]))
        if os.path.exists(file_path):
            os.remove(file_path)

    execute("DELETE FROM dbo.task_files WHERE task_id = ?", (task_id,))
    Task.delete_task(task_id, project_id=project["project_id"])
    flash("Task deleted.", "success")
    return redirect(url_for("board.show_board", project_id=project["project_id"]))

#om
@task_bp.route("/files/delete/<int:file_id>", methods=["POST"])
def delete_task_file(file_id):
    if "user_id" not in session:
        return redirect(url_for("auth.auth_page"))

    user_id = session["user_id"]

    rows = query_all(
        """
        SELECT task_id, stored_name, uploaded_by
        FROM dbo.task_files
        WHERE file_id = ?
        """,
        (file_id,)
    )

    if not rows:
        return redirect(url_for("project.projects_page"))

    file = rows[0]
    task = Task.get_by_id(file["task_id"])
    project = Project.get_by_id(task.project_id)

    if file["uploaded_by"] != user_id and not _is_project_admin(project, user_id):
        flash("You cannot delete this file.", "error")
        return redirect(url_for("task.edit_task", task_id=task.task_id))

    file_path = os.path.join(
        _get_upload_dir(),
        secure_filename(file["stored_name"])
    )

    if os.path.exists(file_path):
        os.remove(file_path)

    execute(
        "DELETE FROM dbo.task_files WHERE file_id = ?",
        (file_id,)
    )

    flash("File deleted successfully.", "success")

    return redirect(url_for("task.edit_task", task_id=task.task_id))
