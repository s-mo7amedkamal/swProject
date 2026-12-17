from unittest.mock import patch
from werkzeug.security import generate_password_hash
from models.task import Task
from models.user import User
from models.project import Project
from models.board import Board


def test_task_creation_defaults():
    task = Task(1, 10, "Build Login", "Login form", "2026-12-20")
    assert task.task_id == 1
    assert task.project_id == 10
    assert task.title == "Build Login"
    assert task.description == "Login form"
    assert task.due_date == "2026-12-20"
    assert task.status == "To Do"
    assert task.files_enabled is False
    assert task.is_completed is False


@patch("models.task.query_one", return_value={"task_id": 1})
def test_task_title_exists(mock_query_one):
    assert Task.title_exists(10, "Build Login") is True
    assert mock_query_one.called


def test_user_sign_in_missing_fields():
    ok, msg, user = User.sign_in("", "", "")
    assert ok is False
    assert user is None
    assert msg


@patch("models.user.query_one")
def test_user_login_success(mock_query_one):
    mock_query_one.return_value = {
        "user_id": 1,
        "username": "ali",
        "google_email": "ali@zewail.edu",
        "password_hash": generate_password_hash("secret"),
    }
    user = User.login("ali", "secret")
    assert user is not None
    assert user["username"] == "ali"


def test_project_create_requires_name():
    ok, msg, project = Project.create_project(1, "   ", "desc")
    assert ok is False
    assert project is None
    assert msg


@patch("models.board.execute", return_value=4)
def test_board_create_project(mock_execute):
    board = Board.create_project(10)
    assert board["board_id"] == 4
    assert board["project_id"] == 10
    assert mock_execute.called
