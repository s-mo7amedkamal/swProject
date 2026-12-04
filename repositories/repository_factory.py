from repositories.task_repository import TaskRepository


class RepositoryFactory:
    @staticmethod
    def get_repository(entity_type):
        if entity_type == "task":
            return TaskRepository()
        else:
            raise ValueError("Unknown repository type")
