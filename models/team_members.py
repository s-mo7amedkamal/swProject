from db import sqlconn, next_id


class TeamMembers:
    @staticmethod
    def add_member(project_id, user_id, role="Member"):
        if role not in ("Admin", "Member"):
            role = "Member"

        member_row = {
            "member_id": next_id("member_id"),
            "project_id": project_id,
            "user_id": user_id,
            "role": role,
        }
        sqlconn["project_members"].append(member_row)
        return member_row

    @staticmethod
    def get_projects_for_user(user_id):
        return [
            row["project_id"]
            for row in sqlconn["project_members"]
            if row["user_id"] == user_id
        ]

    @staticmethod
    def get_users_project(user_id):
        return TeamMembers.get_projects_for_user(user_id)