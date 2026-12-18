from db import execute, query_all, query_one


class TaskRepository:
    def list_by_project(self, project_id, keyword=""):
        if keyword:
            like_val = f"%{keyword.strip()}%"
            return query_all(
                """
                SELECT task_id, project_id, title, description, due_date,
                       status, assigned_to, files_enabled, is_completed
                FROM dbo.tasks
                WHERE project_id = ? AND (title LIKE ? OR description LIKE ?)
                ORDER BY task_id ASC
                """,
                (project_id, like_val, like_val),
            )
        return query_all(
            """
            SELECT task_id, project_id, title, description, due_date,
                   status, assigned_to, files_enabled, is_completed
            FROM dbo.tasks
            WHERE project_id = ?
            ORDER BY task_id ASC
            """,
            (project_id,),
        )

    def get_by_id(self, task_id):
        return query_one(
            """
            SELECT task_id, project_id, title, description, due_date,
                   status, assigned_to, files_enabled, is_completed
            FROM dbo.tasks
            WHERE task_id = ?
            """,
            (task_id,),
        )

    def title_exists(self, project_id, title):
        row = query_one(
            """
            SELECT TOP 1 task_id
            FROM dbo.tasks
            WHERE project_id = ? AND LOWER(LTRIM(RTRIM(title))) = LOWER(?)
            """,
            (project_id, title.strip()),
        )
        return row is not None

    def create(self, project_id, title, description, due_date, status, assigned_to, files_enabled, is_completed):
        return execute(
            """
            INSERT INTO dbo.tasks
            (project_id, title, description, due_date, status,
             assigned_to, files_enabled, is_completed)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                title,
                description,
                due_date,
                status,
                assigned_to,
                1 if files_enabled else 0,
                1 if is_completed else 0,
            ),
            return_identity=True,
        )

    def update(self, task_id, project_id, title, description, due_date, status, assigned_to, files_enabled, is_completed):
        execute(
            """
            UPDATE dbo.tasks
            SET title = ?, description = ?, due_date = ?, status = ?,
                assigned_to = ?, files_enabled = ?, is_completed = ?
            WHERE task_id = ? AND project_id = ?
            """,
            (
                title,
                description,
                due_date,
                status,
                assigned_to,
                1 if files_enabled else 0,
                1 if is_completed else 0,
                task_id,
                project_id,
            ),
        )

    def toggle_complete(self, task_id, is_completed, project_id=None):
        if project_id is not None:
            if is_completed:
                execute(
                    "UPDATE dbo.tasks SET is_completed = 1, status = 'Done' WHERE task_id = ? AND project_id = ?",
                    (task_id, project_id),
                )
            else:
                execute(
                    "UPDATE dbo.tasks SET is_completed = 0 WHERE task_id = ? AND project_id = ?",
                    (task_id, project_id),
                )
        else:
            if is_completed:
                execute(
                    "UPDATE dbo.tasks SET is_completed = 1, status = 'Done' WHERE task_id = ?",
                    (task_id,),
                )
            else:
                execute(
                    "UPDATE dbo.tasks SET is_completed = 0 WHERE task_id = ?",
                    (task_id,),
                )

    def delete(self, task_id, project_id):
        execute("DELETE FROM dbo.task_files WHERE task_id = ?", (task_id,))
        execute("DELETE FROM dbo.tasks WHERE task_id = ? AND project_id = ?", (task_id, project_id))

    def list_files(self, task_id):
        return query_all(
            """
            SELECT tf.file_id, tf.task_id, tf.uploaded_by, tf.original_name,
                   tf.stored_name, tf.file_type, tf.file_path, tf.uploaded_at,
                   u.username AS uploaded_by_name
            FROM dbo.task_files tf
            JOIN dbo.users u ON tf.uploaded_by = u.user_id
            WHERE tf.task_id = ?
            ORDER BY tf.file_id DESC
            """,
            (task_id,),
        )

    def add_file(self, task_id, uploaded_by, original_name, stored_name, file_type, file_path):
        return execute(
            """
            INSERT INTO dbo.task_files (task_id, uploaded_by, original_name, stored_name, file_type, file_path)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (task_id, uploaded_by, original_name, stored_name, file_type, file_path),
            return_identity=True,
        )

    def get_file_by_stored_name(self, stored_name):
        return query_one(
            """
            SELECT file_id, task_id, uploaded_by, original_name, stored_name, file_type, file_path
            FROM dbo.task_files
            WHERE stored_name = ?
            """,
            (stored_name,),
        )

    def get_file_by_id(self, file_id):
        return query_one(
            """
            SELECT file_id, task_id, uploaded_by, original_name, stored_name, file_type, file_path
            FROM dbo.task_files
            WHERE file_id = ?
            """,
            (file_id,),
        )

    def delete_file(self, file_id):
        execute("DELETE FROM dbo.task_files WHERE file_id = ?", (file_id,))
