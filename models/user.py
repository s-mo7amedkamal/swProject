from db import sqlconn, hash_password, next_id, password_check


class User:
    def __init__(self, user_id, username, google_email, password_hashed):
        self.user_id = user_id
        self.username = username
        self.google_email = google_email
        self.password_hashed = password_hashed

    @staticmethod
    def find_username(username):
        for row in sqlconn["users"]:
            if row["username"].lower() == username.strip().lower():
                return row
        return None

    @staticmethod
    def find_email(google_email):
        for row in sqlconn["users"]:
            if row["google_email"].lower() == google_email.strip().lower():
                return row
        return None

    @staticmethod
    def sign_in(google_email, username, password):
        clean_email = google_email.strip().lower()
        clean_username = username.strip()

        if not clean_email or not clean_username or not password:
            return False, "Google email, username, and password are required", None

        if User.find_email(clean_email):
            return False, "Account already registered.", None

        if User.find_username(clean_username):
            return False, "Username already taken.", None

        user_row = {
            "user_id": next_id("user_id"),
            "username": clean_username,
            "google_email": clean_email,
            "password_hashed": hash_password(password),
        }
        sqlconn["users"].append(user_row)

        profile_row = {
            "profile_id": next_id("profile_id"),
            "user_id": user_row["user_id"],
            "display_name": clean_username,
            "profile_picture": None,
        }
        sqlconn["profiles"].append(profile_row)

        return True, "Account created successfully.", user_row

    @staticmethod
    def login(username, password):
        user_row = User.find_username(username)
        if not user_row:
            return None
        if not password_check(password, user_row["password_hashed"]):
            return None
        return user_row