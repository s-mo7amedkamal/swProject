class Task:
    def __init__(
        self,
        task_id,
        title,
        description,
        due_date,
        status="To Do",
        assigned_to="",
        files_enabled=False,
        is_completed=False,
    ):
        self.task_id = task_id
        self.title = title
        self.description = description
        self.due_date = due_date
        self.status = status
        self.assigned_to = assigned_to
        self.files_enabled = files_enabled
        self.is_completed = is_completed

    def update_status(self, new_status):
        self.status = new_status

    def mark_complete(self):
        self.is_completed = True
        self.status = "Done"
