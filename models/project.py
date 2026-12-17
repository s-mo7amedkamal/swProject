from db import execute, query_all, query_one


class Project:
    @staticmethod
    def create_project(admin_id, name, description=""):
        if not admin_id:
            return False, "A valid user session is required to create a project.", None

        clean_name = (name or "").strip()
        clean_desc = (description or "").strip()
        if not clean_name:
            return False, "Project name is required.", None

        project_id = execute(
            """
            INSERT INTO dbo.projects (admin_id, name, description, status)
            VALUES (?, ?, ?, 'Active')
            """,
            (admin_id, clean_name, clean_desc),
            return_identity=True,
        )

        if not project_id:
            return False, "Failed to retrieve new project ID from database.", None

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

        project = query_one(
            """
            SELECT project_id, admin_id, name, description, status
            FROM dbo.projects
            WHERE project_id = ?
            """,
            (project_id,),
        )
        return True, "Project created successfully.", project

    @staticmethod
    def get_projects_for_user(user_id):
        if not user_id:
            return []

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

    @staticmethod
    def list_by_user(user_id):
        return Project.get_projects_for_user(user_id)

    @staticmethod
    def get_by_id(project_id):
        if not project_id:
            return None

        return query_one(
            """
            SELECT project_id, admin_id, name, description, status
            FROM dbo.projects
            WHERE project_id = ?
            """,
            (project_id,),
        )

    @staticmethod
    def user_has_access(project_id, user_id):
        if not project_id or not user_id:
            return False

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

    @staticmethod
    def delete_project(project_id, user_id):
        project = Project.get_by_id(project_id)
        if not project:
            return False, "Project not found."

        if project["admin_id"] != user_id:
            return False, "Only the project admin can delete this project."

        execute("DELETE FROM dbo.tasks WHERE project_id = ?", (project_id,))
        execute("DELETE FROM dbo.boards WHERE project_id = ?", (project_id,))
        execute("DELETE FROM dbo.project_members WHERE project_id = ?", (project_id,))
        execute("DELETE FROM dbo.projects WHERE project_id = ?", (project_id,))
        return True, "Project deleted successfully."