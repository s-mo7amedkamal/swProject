import io
from unittest.mock import patch
from models.task import Task


def _login(client, user_id=1, username="ali", project_id=10):
    with client.session_transaction() as sess:
        sess["user_id"] = user_id
        sess["username"] = username
        sess["current_project_id"] = project_id


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200


@patch("controllers.authentication_controller.User.login", return_value=None)
def test_login_invalid_returns_401(mock_login, client):
    response = client.post("/login", data={"username": "ali", "password": "wrong"})
    assert response.status_code == 401
    assert mock_login.called


@patch("controllers.authentication_controller.User.login")
def test_login_valid_redirects(mock_login, client):
    mock_login.return_value = {"user_id": 1, "username": "ali", "google_email": "ali@zewail.edu"}
    response = client.post("/login", data={"username": "ali", "password": "secret"})
    assert response.status_code == 302


def test_projects_page_requires_login(client):
    response = client.get("/projects")
    assert response.status_code == 302


@patch("controllers.poject_controller.Project.create_project")
def test_create_project_route(mock_create, client):
    _login(client)
    mock_create.return_value = (True, "Project created successfully.", {"project_id": 10})
    response = client.post("/projects/create", data={"name": "Kanban", "description": "Demo"})
    assert response.status_code == 302
    assert mock_create.called


@patch("controllers.board_controller.Task.get_all_by_project")
@patch("controllers.board_controller.Project.get_by_id")
@patch("controllers.board_controller.Project.user_has_access", return_value=True)
def test_board_page_renders_tasks(mock_access, mock_get_proj, mock_get_tasks, client):
    _login(client)
    mock_get_proj.return_value = {"project_id": 10, "admin_id": 1, "name": "Kanban"}
    mock_get_tasks.return_value = [Task(1, 10, "Design UI", "Wireframes", "2026-12-20", "To Do", "ali", True, False)]
    response = client.get("/board/")
    assert response.status_code == 200
    assert b"Design UI" in response.data
    assert b"2026-12-20" in response.data


@patch("controllers.board_controller.Task.toggle_complete")
@patch("controllers.board_controller.Project.get_by_id")
@patch("controllers.board_controller.Project.user_has_access", return_value=True)
def test_board_toggle_checkbox_route(mock_access, mock_get_proj, mock_toggle, client):
    _login(client)
    mock_get_proj.return_value = {"project_id": 10, "admin_id": 1, "name": "Kanban"}
    response = client.post("/board/toggle/1", data={"is_completed": "on"})
    assert response.status_code == 302
    mock_toggle.assert_called_once_with(1, True, project_id=10)


@patch("controllers.task_controller._save_uploaded_files", return_value=1)
@patch("controllers.task_controller.Task.add_task")
@patch("controllers.task_controller.TeamMember.list_members_for_project", return_value=[])
@patch("controllers.task_controller.Project.get_by_id")
@patch("controllers.task_controller.Project.user_has_access", return_value=True)
def test_create_task_with_file_upload_route(mock_access, mock_get_proj, mock_members, mock_add, mock_save, client):
    _login(client)
    mock_get_proj.return_value = {"project_id": 10, "admin_id": 1, "name": "Kanban"}
    mock_add.return_value = Task(5, 10, "SRS File", "Attach PDF", "2026-12-25", "To Do", "ali", True, False)
    response = client.post(
        "/tasks/create",
        data={
            "title": "SRS File",
            "description": "Attach PDF",
            "due_date": "2026-12-25",
            "status": "To Do",
            "assigned_to": "ali",
            "files_enabled": "on",
            "task_files": (io.BytesIO(b"pdf-bytes"), "spec.pdf"),
        },
        content_type="multipart/form-data",
    )
    assert response.status_code == 302
    assert mock_save.called

def test_notifications_page_requires_login(client):
    response = client.get("/notifications/")
    assert response.status_code == 302


def test_notifications_page_loads_for_logged_user(client):
    _login(client)

    with patch("controllers.notification_controller.Notification.create_due_today_reminders") as reminders, \
         patch("controllers.notification_controller.Notification.get_for_user", return_value=[]) as get_notifications, \
         patch("controllers.notification_controller.render_template", return_value="Notifications"):

        response = client.get("/notifications/")

        assert response.status_code == 200
        reminders.assert_called_once_with(1)
        get_notifications.assert_called_once_with(1)
