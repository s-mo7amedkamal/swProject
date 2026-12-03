from db import sqlconn, next_id

class Board:
    @staticmethod
    def create_project(project_id):
        board_row = {
            "board_id": next_id("board_id"),
            "project_id": project_id
        }
        sqlconn["boards"].append(board_row)
        return board_row