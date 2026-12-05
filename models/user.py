from werkzeug.security import check_password_hash, generate_password_hash
from db import execute, query_one


class User:
    @staticmethod
    def sign_in(google_email, username, password):
        clean_email = (google_email or "").strip().lower()
        clean_username = (username or "").strip()
        raw_password = password or ""

        if not clean_email or not clean_username or not raw_password:
            return False, "Google email, username, and password are required.", None

        if "@" not in clean_email or "." not in clean_email.split("@")[-1]:
            return False, "Please enter a valid email address.", None

        existing = query_one(
            """
            SELECT user_id, username, google_email
            FROM dbo.users
            WHERE LOWER(google_email) = ? OR LOWER(username) = LOWER(?)
            """,
            (clean_email, clean_username),
        )
        if existing:
            return False, "An account with that email or username already exists.", None

        password_hash = generate_password_hash(raw_password)
        user_id = execute(
            """
            INSERT INTO dbo.users (username, google_email, password_hash)
            VALUES (?, ?, ?)
            """,
            (clean_username, clean_email, password_hash),
            return_identity=True,
        )

        user_row = {
            "user_id": user_id,
            "username": clean_username,
            "google_email": clean_email,
        }
        return True, "Account created successfully.", user_row

    @staticmethod
    def login(username_or_email, password):
        identifier = (username_or_email or "").strip()
        raw_password = password or ""

        if not identifier or not raw_password:
            return None

        user = query_one(
            """
            SELECT user_id, username, google_email, password_hash
            FROM dbo.users
            WHERE LOWER(username) = LOWER(?) OR LOWER(google_email) = LOWER(?)
            """,
            (identifier, identifier),
        )
        if not user:
            return None

        if not check_password_hash(user["password_hash"], raw_password):
            return None

        return {
            "user_id": user["user_id"],
            "username": user["username"],
            "google_email": user["google_email"],
        }