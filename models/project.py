from db import sqlconn, next_id
from models.board import Board
from models.team_members import TeamMembers

class Project:
    @staticmethod
    def create_project(admin_id, name, description):
        clean_name = name.strip()
        clean_desc = description.strip() if description and description.strip() else None

        if not clean_name:
            return  False, "Project name can not be empty.", None

        project_row = {
            "project_id": next_id("project_id"),
            "admin_id": admin_id,
            "name": clean_name,
            "description": clean_desc,
            "status": "Active"
        }
        sqlconn["projects"].append(project_row)

        Board.create_project(project_row["project_id"])
        TeamMembers.add_member(project_row["project_id"], admin_id, role="Admin")
        return True, "Project created.", project_row

    @staticmethod
    def list_by_user(user_id):
        member_project_ids = set(TeamMembers.get_users_project(user_id))
        return [
            p for p in sqlconn["projects"]
            if p["admin_id"] == user_id or p["project_id"] in member_project_ids
        ]