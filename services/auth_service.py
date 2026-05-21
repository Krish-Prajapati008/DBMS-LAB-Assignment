"""Authentication service using SHA256 password hashing."""

import hashlib


class AuthService:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def hash_password(password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def login(self, username: str, password: str):
        query = """
            SELECT id, username, role, is_active
            FROM users
            WHERE username=%s AND password_hash=%s
            LIMIT 1
        """
        return self.db.execute(query, (username, self.hash_password(password)), fetchone=True)

    def create_user(self, username: str, password: str, role: str):
        query = """
            INSERT INTO users (username, password_hash, role, is_active)
            VALUES (%s, %s, %s, 1)
        """
        return self.db.execute(query, (username, self.hash_password(password), role), commit=True)

    def list_users(self):
        return self.db.execute(
            "SELECT id, username, role, is_active, created_at FROM users ORDER BY id DESC",
            fetchall=True,
        )

    def update_user_status(self, user_id: int, is_active: int):
        self.db.execute("UPDATE users SET is_active=%s WHERE id=%s", (is_active, user_id), commit=True)
