from unittest.mock import patch
from repositories.user_repository import UserRepository
from repositories.project_repository import ProjectRepository
from repositories.member_repository import MemberRepository
from repositories.task_repository import TaskRepository


@patch("repositories.user_repository.execute", return_value=7)
@patch("repositories.user_repository.query_one")
def test_user_repository_methods(mock_one, mock_exec):
    repo = UserRepository()
    mock_one.return_value = {"user_id": 7, "username": "ali", "google_email": "ali@zewail.edu"}
    assert repo.find_by_email("ali@zewail.edu")["user_id"] == 7
    assert repo.find_by_identifier("ali")["username"] == "ali"
    assert repo.find_by_email_or_username("ali@zewail.edu", "ali")["user_id"] == 7
    assert repo.create("ali", "ali@zewail.edu", "hash") == 7
    assert mock_exec.called


@patch("repositories.project_repository.execute", return_value=3)
@patch("repositories.project_repository.query_all")
@patch("repositories.project_repository.query_one")
def test_project_repository_methods(mock_one, mock_all, mock_exec):
    repo = ProjectRepository()
    mock_one.return_value = {"project_id": 3, "admin_id": 1, "name": "Kanban", "description": "", "status": "Active"}
    mock_all.return_value = [mock_one.return_value]
    created = repo.create(1, "Kanban", "")
    assert created["project_id"] == 3
    assert len(repo.get_for_user(1)) == 1
    assert repo.user_has_access(3, 1) is True
    repo.mark_completed(3)
    repo.delete(3)
    assert mock_exec.call_count >= 6


@patch("repositories.member_repository.execute", return_value=11)
@patch("repositories.member_repository.query_all")
@patch("repositories.member_repository.query_one")
def test_member_repository_methods(mock_one, mock_all, mock_exec):
    repo = MemberRepository()
    mock_all.return_value = [{"member_id": 11, "username": "ali", "role": "Member"}]
    mock_one.return_value = {"member_id": 11, "role": "Member"}
    assert len(repo.list_by_project(3)) == 1
    assert repo.find_membership(3, 7)["member_id"] == 11
    assert repo.add_member(3, 7, "Member") == 11
    repo.remove_member(3, 11)
    assert mock_exec.call_count == 2


@patch("repositories.task_repository.execute", return_value=5)
@patch("repositories.task_repository.query_all")
@patch("repositories.task_repository.query_one")
def test_task_repository_methods(mock_one, mock_all, mock_exec):
    repo = TaskRepository()
    mock_all.return_value = [{"task_id": 5, "title": "Docs", "status": "To Do"}]
    mock_one.return_value = {"task_id": 5, "file_id": 2, "original_name": "a.pdf"}
    assert len(repo.list_by_project(3)) == 1
    assert len(repo.list_by_project(3, keyword="Docs")) == 1
    assert repo.get_by_id(5)["task_id"] == 5
    assert repo.title_exists(3, "Docs") is True
    assert repo.create(3, "Docs", "desc", "2026-12-20", "To Do", "ali", True, False) == 5
    repo.update(5, 3, "Docs2", "desc", "2026-12-20", "In Progress", "ali", True, False)
    repo.toggle_complete(5, True, project_id=3)
    repo.toggle_complete(5, False, project_id=3)
    repo.toggle_complete(5, True)
    repo.toggle_complete(5, False)
    repo.delete(5, 3)
    assert len(repo.list_files(5)) == 1
    assert repo.add_file(5, 1, "a.pdf", "uuid.pdf", "PDF", "uploads/tasks/uuid.pdf") == 5
    assert repo.get_file_by_stored_name("uuid.pdf")["file_id"] == 2
    assert repo.get_file_by_id(2)["file_id"] == 2
    repo.delete_file(2)
    assert mock_exec.call_count >= 9
