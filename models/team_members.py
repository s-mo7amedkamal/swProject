from db import execute, query_all, query_one


class TeamMember:
    @staticmethod
    def add_member(project_id, user_id, role="Member"):
        if role not in ("Admin", "Member"):
            role = "Member"

        member_id = execute(
            """
            INSERT INTO dbo.project_members (project_id, user_id, role)
            VALUES (?, ?, ?)
            """,
            (project_id, user_id, role),
            return_identity=True,
        )
        return {
            "member_id": member_id,
            "project_id": project_id,
            "user_id": user_id,
            "role": role,
        }

    @staticmethod
    def add_member_by_email(project_id, requester_id, member_email, role="Member"):
        clean_email = (member_email or "").strip().lower()
        if not clean_email:
            return False, "Please enter a team member email."

        # Verify the requester is an Admin of this project
        admin_check = query_one(
            """
            SELECT 1
            FROM dbo.projects p
            LEFT JOIN dbo.project_members pm
              ON pm.project_id = p.project_id AND pm.user_id = ?
            WHERE p.project_id = ?
              AND (p.admin_id = ? OR pm.role = 'Admin')
            """,
            (requester_id, project_id, requester_id),
        )
        if not admin_check:
            return False, "Only project Admins can add team members."

        # Find the user by email
        target_user = query_one(
            """
            SELECT user_id, username, google_email
            FROM dbo.users
            WHERE LOWER(google_email) = ?
            """,
            (clean_email,),
        )
        if not target_user:
            return False, f"No registered user found with email '{clean_email}'."

        # Prevent duplicate membership
        already_member = query_one(
            """
            SELECT member_id
            FROM dbo.project_members
            WHERE project_id = ? AND user_id = ?
            """,
            (project_id, target_user["user_id"]),
        )
        if already_member:
            return False, f"{target_user['username']} is already a member of this project."

        TeamMember.add_member(project_id, target_user["user_id"], role=role)
        return True, f"Added {target_user['username']} ({target_user['google_email']}) to the project."

    @staticmethod
    def list_members_for_project(project_id):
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

    @staticmethod
    def get_projects_for_user(user_id):
        rows = query_all(
            "SELECT project_id FROM dbo.project_members WHERE user_id = ?",
            (user_id,),
        )
        return [row["project_id"] for row in rows]

    @staticmethod
    def get_users_project(user_id):
        return TeamMember.get_projects_for_user(user_id)


TeamMembers = TeamMember