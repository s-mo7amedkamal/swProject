from db import execute


class Board:
    @staticmethod
    def create_project(project_id):
        board_id = execute(
            """
            INSERT INTO dbo.boards (project_id)
            VALUES (?)
            """,
            (project_id,),
            return_identity=True,
        )
        return {
            "board_id": board_id,
            "project_id": project_id,
        }