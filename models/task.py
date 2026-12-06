
from db import execute, query_all, query_one


class Comment:
    def __init__(self, comment_id, content, timestamp):
        self.comment_id = comment_id
        self.content = content
        self.timestamp = timestamp

    @classmethod
    def add_comment(cls, task_id, content):
        execute(
            """
            INSERT INTO dbo.task_comments (task_id, content)
            VALUES (?, ?)
            """,
            (task_id, content),
        )

    @classmethod
    def get_by_task(cls, task_id):
        rows = query_all(
            """
            SELECT comment_id, content, created_at
            FROM dbo.task_comments
            WHERE task_id = ?
            ORDER BY comment_id ASC
            """,
            (task_id,),
        )

        comments = []
        for row in rows:
            comments.append(
                cls(
                    row["comment_id"],
                    row["content"],
                    row["created_at"],
                )
            )

        return comments


class Task:
    def __init__(
        self,
        task_id,
        project_id,
        title,
        description,
        due_date,
        status="To Do",
        assigned_to="",
        files_enabled=False,
        is_completed=False,
    ):
        self.task_id = task_id
        self.project_id = project_id
        self.title = title
        self.description = description or ""
        self.due_date = due_date or ""
        self.status = status or "To Do"
        self.assigned_to = assigned_to or ""
        self.files_enabled = bool(files_enabled)
        self.is_completed = bool(is_completed)

    def can_add_file(self):
        return self.files_enabled

    def is_valid_file(self, filename):
        allowed_extensions = (".pdf", ".txt", ".png", ".jpg", ".jpeg")
        return filename.lower().endswith(allowed_extensions)

    def update_status(self, new_status):
        self.status = new_status
        execute(
            "UPDATE dbo.tasks SET status = ? WHERE task_id = ? AND project_id = ?",
            (self.status, self.task_id, self.project_id),
        )

    def mark_complete(self):
        self.is_completed = True
        self.status = "Done"
        execute(
            "UPDATE dbo.tasks SET is_completed = 1, status = 'Done' WHERE task_id = ? AND project_id = ?",
            (self.task_id, self.project_id),
        )

    @classmethod
    def _from_row(cls, row):
        return cls(
            task_id=row["task_id"],
            project_id=row["project_id"],
            title=row["title"],
            description=row["description"],
            due_date=row["due_date"],
            status=row["status"],
            assigned_to=row["assigned_to"],
            files_enabled=row["files_enabled"],
            is_completed=row["is_completed"],
        )

    @classmethod
    def get_all_by_project(cls, project_id):
        rows = query_all(
            """
            SELECT task_id, project_id, title, description, due_date,
                   status, assigned_to, files_enabled, is_completed
            FROM dbo.tasks
            WHERE project_id = ?
            ORDER BY task_id ASC
            """,
            (project_id,),
        )
        return [cls._from_row(r) for r in rows]

    @classmethod
    def get_by_id(cls, task_id, project_id=None):
        if project_id is not None:
            row = query_one(
                """
                SELECT task_id, project_id, title, description, due_date,
                       status, assigned_to, files_enabled, is_completed
                FROM dbo.tasks
                WHERE task_id = ? AND project_id = ?
                """,
                (task_id, project_id),
            )
        else:
            row = query_one(
                """
                SELECT task_id, project_id, title, description, due_date,
                       status, assigned_to, files_enabled, is_completed
                FROM dbo.tasks
                WHERE task_id = ?
                """,
                (task_id,),
            )

        return cls._from_row(row) if row else None

    @classmethod
    def title_exists(cls, project_id, title):
        row = query_one(
            """
            SELECT TOP 1 task_id
            FROM dbo.tasks
            WHERE project_id = ?
            AND LOWER(LTRIM(RTRIM(title))) = LOWER(?)
            """,
            (project_id, title.strip()),
        )

        return row is not None

    @classmethod
    def add_task(
        cls, project_id, title, description, due_date,
        status, assigned_to, files_enabled, is_completed
    ):
        if not project_id:
            raise ValueError("A valid project_id is required.")

        title = (title or "").strip()

        if not title:
            raise ValueError("Task title is required.")

        if cls.title_exists(project_id, title):
            raise ValueError(
                "A task with this name already exists in this project."
            )

        new_id = execute(
            """
            INSERT INTO dbo.tasks
            (project_id, title, description, due_date, status,
             assigned_to, files_enabled, is_completed)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id, title, description, due_date, status,
                assigned_to, 1 if files_enabled else 0,
                1 if is_completed else 0,
            ),
            return_identity=True,
        )

        return cls(
            new_id, project_id, title, description, due_date,
            status, assigned_to, files_enabled, is_completed,
        )

    @classmethod
    def update_task(
        cls, task_id, project_id, title, description,
        due_date, status, assigned_to, files_enabled, is_completed
    ):
        execute(
            """
            UPDATE dbo.tasks
            SET title = ?, description = ?, due_date = ?, status = ?,
                assigned_to = ?, files_enabled = ?, is_completed = ?
            WHERE task_id = ? AND project_id = ?
            """,
            (
                title, description, due_date, status, assigned_to,
                1 if files_enabled else 0,
                1 if is_completed else 0,
                task_id, project_id,
            ),
        )

    @classmethod
    def toggle_complete(cls, task_id, is_completed, project_id=None):
        if project_id is not None:
            if is_completed:
                execute(
                    """
                    UPDATE dbo.tasks
                    SET is_completed = 1, status = 'Done'
                    WHERE task_id = ? AND project_id = ?
                    """,
                    (task_id, project_id),
                )
            else:
                execute(
                    """
                    UPDATE dbo.tasks
                    SET is_completed = 0
                    WHERE task_id = ? AND project_id = ?
                    """,
                    (task_id, project_id),
                )
        else:
            if is_completed:
                execute(
                    """
                    UPDATE dbo.tasks
                    SET is_completed = 1, status = 'Done'
                    WHERE task_id = ?
                    """,
                    (task_id,),
                )
            else:
                execute(
                    "UPDATE dbo.tasks SET is_completed = 0 WHERE task_id = ?",
                    (task_id,),
                )

    @classmethod
    def delete_task(cls, task_id, project_id):
        execute(
            "DELETE FROM dbo.task_files WHERE task_id = ?",
            (task_id,),
        )

        execute(
            """
            DELETE FROM dbo.tasks
            WHERE task_id = ? AND project_id = ?
            """,
            (task_id, project_id),
        )
