from db import execute, query_all


class ChatMessage:
    @staticmethod
    def add_message(project_id, user_id, content):
        clean_content = (content or "").strip()
        if not project_id or not user_id or not clean_content:
            return None

        return execute(
            """
            INSERT INTO dbo.chat_messages (project_id, user_id, content)
            VALUES (?, ?, ?)
            """,
            (project_id, user_id, clean_content),
            return_identity=True,
        )

    @staticmethod
    def get_by_project(project_id):
        return query_all(
            """
            SELECT m.message_id, m.project_id, m.user_id, u.username, m.content, m.created_at
            FROM dbo.chat_messages m
            JOIN dbo.users u ON m.user_id = u.user_id
            WHERE m.project_id = ?
            ORDER BY m.message_id ASC
            """,
            (project_id,),
        )