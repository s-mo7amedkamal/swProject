from db import execute, query_all, query_one


class Notification:
    @staticmethod
    def create(user_id, message):
        clean_msg = (message or "").strip()
        if not user_id or not clean_msg:
            return None

        return execute(
            """
            INSERT INTO dbo.notifications (user_id, message)
            VALUES (?, ?)
            """,
            (user_id, clean_msg),
            return_identity=True,
        )

    @staticmethod
    def get_for_user(user_id):
        return query_all(
            """
            SELECT notification_id, user_id, message, is_read, created_at
            FROM dbo.notifications
            WHERE user_id = ?
            ORDER BY notification_id DESC
            """,
            (user_id,),
        )

    @staticmethod
    def count_unread(user_id):
        row = query_one(
            """
            SELECT COUNT(*) AS unread_count
            FROM dbo.notifications
            WHERE user_id = ? AND is_read = 0
            """,
            (user_id,),
        )
        return row["unread_count"] if row else 0

    @staticmethod
    def mark_read(notification_id, user_id):
        execute(
            """
            UPDATE dbo.notifications
            SET is_read = 1
            WHERE notification_id = ? AND user_id = ?
            """,
            (notification_id, user_id),
        )

    @staticmethod
    def mark_all_read(user_id):
        execute(
            """
            UPDATE dbo.notifications
            SET is_read = 1
            WHERE user_id = ?
            """,
            (user_id,),
        )