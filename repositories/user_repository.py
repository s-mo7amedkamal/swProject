from db import execute, query_one


class UserRepository:
    def find_by_email_or_username(self, email, username):
        return query_one(
            """
            SELECT user_id, username, google_email
            FROM dbo.users
            WHERE LOWER(google_email) = LOWER(?) OR LOWER(username) = LOWER(?)
            """,
            (email, username),
        )

    def find_by_identifier(self, identifier):
        return query_one(
            """
            SELECT user_id, username, google_email, password_hash
            FROM dbo.users
            WHERE LOWER(username) = LOWER(?) OR LOWER(google_email) = LOWER(?)
            """,
            (identifier, identifier),
        )

    def find_by_email(self, email):
        return query_one(
            """
            SELECT user_id, username, google_email
            FROM dbo.users
            WHERE LOWER(google_email) = LOWER(?)
            """,
            (email,),
        )

    def create(self, username, google_email, password_hash):
        return execute(
            """
            INSERT INTO dbo.users (username, google_email, password_hash)
            VALUES (?, ?, ?)
            """,
            (username, google_email, password_hash),
            return_identity=True,
        )
