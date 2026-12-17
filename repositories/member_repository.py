from db import execute, query_all, query_one


class MemberRepository:
    def list_by_project(self, project_id):
        return query_all(
            """
            SELECT pm.member_id, pm.project_id, pm.user_id, pm.role, u.username, u.google_email
            FROM dbo.project_members pm
            INNER JOIN dbo.users u ON u.user_id = pm.user_id
            WHERE pm.project_id = ?
            ORDER BY CASE WHEN pm.role = 'Admin' THEN 0 ELSE 1 END, u.username ASC
            """,
            (project_id,),
        )

    def find_membership(self, project_id, user_id):
        return query_one(
            """
            SELECT member_id, role
            FROM dbo.project_members
            WHERE project_id = ? AND user_id = ?
            """,
            (project_id, user_id),
        )

    def add_member(self, project_id, user_id, role="Member"):
        return execute(
            """
            INSERT INTO dbo.project_members (project_id, user_id, role)
            VALUES (?, ?, ?)
            """,
            (project_id, user_id, role),
            return_identity=True,
        )

    def remove_member(self, project_id, member_id):
        execute(
            """
            DELETE FROM dbo.project_members
            WHERE project_id = ? AND member_id = ? AND role <> 'Admin'
            """,
            (project_id, member_id),
        )
