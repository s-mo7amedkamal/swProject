from repositories.user_repository import UserRepository
from repositories.project_repository import ProjectRepository
from repositories.task_repository import TaskRepository
from repositories.member_repository import MemberRepository


class RepositoryFactory:
    @staticmethod
    def get_repository(entity_type):
        if entity_type == "user":
            return UserRepository()
        elif entity_type == "project":
            return ProjectRepository()
        elif entity_type == "task":
            return TaskRepository()
        elif entity_type == "member":
            return MemberRepository()
        else:
            raise ValueError(f"Unknown repository type: {entity_type}")
