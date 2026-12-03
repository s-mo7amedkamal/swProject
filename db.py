import hashlib
import hmac
import os


def hash_password(password: str, salt: str | None = None) -> str:
    if salt is None:
        salt = os.urandom(16).hex()
    sec_pass = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
    return f"{salt}${sec_pass}"

def password_check(password: str, stronge_hash: str):
    if "$" not in stronge_hash:
        return False
    salt, expected_pass = stronge_hash.split("$", 1)
    actual_pass = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
    return hmac.compare_digest(actual_pass, expected_pass)

sqlconn = {
    "users":[],
    "profiles":[],
    "projects":[],
    "boards":[],
    "project_members":[],
    "counters":{
        "user_id": 1,
        "profile_id": 1,
        "project_id": 1,
        "board_id": 1,
        "member_id": 1
    },
}

def next_id(key: str):
    val = sqlconn["counters"][key]
    sqlconn["counters"][key] += 1
    return val