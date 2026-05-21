"""Audit trail service."""

from datetime import datetime


class AuditService:
    def __init__(self, db):
        self.db = db

    def log(self, user_id: int, action: str, details: str):
        self.db.execute(
            "INSERT INTO audit_log (user_id, action, details, timestamp) VALUES (%s, %s, %s, %s)",
            (user_id, action, details, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            commit=True,
        )

    def list_logs(self, limit=300):
        return self.db.execute(
            """
            SELECT a.id, COALESCE(u.username, 'N/A') username, a.action, a.details, a.timestamp
            FROM audit_log a
            LEFT JOIN users u ON a.user_id = u.id
            ORDER BY a.id DESC
            LIMIT %s
            """,
            (limit,),
            fetchall=True,
        )
