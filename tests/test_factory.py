import pytest
from app import create_app
from repositories.repository_factory import RepositoryFactory
from repositories.user_repository import UserRepository
from repositories.project_repository import ProjectRepository
from repositories.task_repository import TaskRepository
from repositories.member_repository import MemberRepository


def test_factory_returns_all_repositories():
    assert isinstance(RepositoryFactory.get_repository("user"), UserRepository)
    assert isinstance(RepositoryFactory.get_repository("project"), ProjectRepository)
    assert isinstance(RepositoryFactory.get_repository("task"), TaskRepository)
    assert isinstance(RepositoryFactory.get_repository("member"), MemberRepository)


def test_factory_invalid_type_raises_value_error():
    with pytest.raises(ValueError):
        RepositoryFactory.get_repository("unknown")


def test_app_factory_configurations():
    test_app = create_app("testing")
    assert test_app.config["TESTING"] is True
    assert test_app.config["SECRET_KEY"] == "test-secret-key"
    assert "KanbanTestDB" in test_app.config["MSSQL_CONNECTION_STRING"]

    prod_app = create_app("production")
    assert prod_app.config["TESTING"] is False
    assert prod_app.config["DEBUG"] is False
