from core.file_singleton import FileManager
from models.task import Task


class TaskRepository:
    FIELDNAMES = [
        "task_id",
        "title",
        "description",
        "due_date",
        "status",
        "assigned_to",
        "files_enabled",
        "is_completed",
    ]
    FILE_PATH = "data/tasks.csv"

    def __init__(self):
        self.file = FileManager()

    def get_all(self):
        rows = self.file.read_csv(self.FILE_PATH)
        tasks = []
        for r in rows:
            tasks.append(
                Task(
                    int(r["task_id"]),
                    r["title"],
                    r["description"],
                    r["due_date"],
                    r["status"],
                    r["assigned_to"],
                    r["files_enabled"] == "1",
                    r["is_completed"] == "1",
                )
            )
        return tasks

    def get_by_id(self, task_id):
        for task in self.get_all():
            if task.task_id == task_id:
                return task
        return None

    def save_all(self, tasks):
        rows = []
        for t in tasks:
            rows.append(
                {
                    "task_id": t.task_id,
                    "title": t.title,
                    "description": t.description,
                    "due_date": t.due_date,
                    "status": t.status,
                    "assigned_to": t.assigned_to,
                    "files_enabled": "1" if t.files_enabled else "0",
                    "is_completed": "1" if t.is_completed else "0",
                }
            )
        self.file.write_csv(self.FILE_PATH, self.FIELDNAMES, rows)

    def add_task(self, title, description, due_date, status, assigned_to, files_enabled, is_completed):
        tasks = self.get_all()
        next_id = 1
        if tasks:
            next_id = max(t.task_id for t in tasks) + 1
        new_task = Task(
            next_id,
            title,
            description,
            due_date,
            status,
            assigned_to,
            files_enabled,
            is_completed,
        )
        tasks.append(new_task)
        self.save_all(tasks)
        return new_task

    def update_task(self, task_id, title, description, due_date, status, assigned_to, files_enabled, is_completed):
        tasks = self.get_all()
        for t in tasks:
            if t.task_id == task_id:
                t.title = title
                t.description = description
                t.due_date = due_date
                t.status = status
                t.assigned_to = assigned_to
                t.files_enabled = files_enabled
                t.is_completed = is_completed
                break
        self.save_all(tasks)

    def toggle_complete(self, task_id, is_completed):
        tasks = self.get_all()
        for t in tasks:
            if t.task_id == task_id:
                t.is_completed = is_completed
                if is_completed:
                    t.status = "Done"
                break
        self.save_all(tasks)
