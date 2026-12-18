from db import execute, query_all, query_one


class ProjectRepository:
    def create(self, admin_id, name, description):
        project_id = execute(
            """
            INSERT INTO dbo.projects (admin_id, name, description, status)
            VALUES (?, ?, ?, 'Active')
            """,
            (admin_id, name, description),
            return_identity=True,
        )
        if not project_id:
            return None
        execute(
            """
            INSERT INTO dbo.project_members (project_id, user_id, role)
            VALUES (?, ?, 'Admin')
            """,
            (project_id, admin_id),
        )
        execute(
            """
            INSERT INTO dbo.boards (project_id)
            VALUES (?)
            """,
            (project_id,),
        )
        return self.get_by_id(project_id)

    def get_by_id(self, project_id):
        return query_one(
            """
            SELECT project_id, admin_id, name, description, status
            FROM dbo.projects
            WHERE project_id = ?
            """,
            (project_id,),
        )

    def get_for_user(self, user_id):
        return query_all(
            """
            SELECT DISTINCT p.project_id, p.admin_id, p.name, p.description, p.status
            FROM dbo.projects p
            LEFT JOIN dbo.project_members pm ON p.project_id = pm.project_id
            WHERE p.admin_id = ? OR pm.user_id = ?
            ORDER BY p.project_id DESC
            """,
            (user_id, user_id),
        )

    def user_has_access(self, project_id, user_id):
        row = query_one(
            """
            SELECT 1 AS has_access
            FROM dbo.projects p
            LEFT JOIN dbo.project_members pm ON p.project_id = pm.project_id
            WHERE p.project_id = ? AND (p.admin_id = ? OR pm.user_id = ?)
            """,
            (project_id, user_id, user_id),
        )
        return row is not None

    def mark_completed(self, project_id):
        execute(
            "UPDATE dbo.projects SET status = 'Completed' WHERE project_id = ?",
            (project_id,),
        )

    def delete(self, project_id):
        execute("DELETE FROM dbo.task_files WHERE task_id IN (SELECT task_id FROM dbo.tasks WHERE project_id = ?)", (project_id,))
        execute("DELETE FROM dbo.tasks WHERE project_id = ?", (project_id,))
        execute("DELETE FROM dbo.boards WHERE project_id = ?", (project_id,))
        execute("DELETE FROM dbo.project_members WHERE project_id = ?", (project_id,))
        execute("DELETE FROM dbo.projects WHERE project_id = ?", (project_id,))
