"""Application controller orchestrating services and UI state."""

from __future__ import annotations

from tkinter import messagebox

import customtkinter as ctk

from db import DatabaseManager
from services.analytics_service import AnalyticsService
from services.audit_service import AuditService
from services.auth_service import AuthService
from services.student_service import StudentService
from ui.theme import setup_ctk_theme
from ui.views import LoginView, MainView

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "mysql",
    "database": "spa_enhanced_db",
}


class AppController(ctk.CTk):
    def __init__(self):
        super().__init__()
        setup_ctk_theme()
        self.title("Student Performance Analyzer")
        self.geometry("1460x860")
        self.minsize(1200, 760)
        self.configure(fg_color="#F8FAFC")

        self.current_user = None

        try:
            self.db = DatabaseManager(DB_CONFIG)
            self._ensure_schema_updates()
            self.auth = AuthService(self.db)
            self.student_service = StudentService(self.db)
            self.analytics_service = AnalyticsService(self.db)
            self.audit_service = AuditService(self.db)
        except Exception as exc:
            messagebox.showerror("Database Error", f"Unable to connect to MySQL.\n{exc}")
            self.destroy()
            return

        self.login_view = LoginView(self, self.handle_login)
        self.login_view.pack(fill="both", expand=True)

    def handle_login(self, username: str, password: str):
        try:
            user = self.auth.login(username, password)
            if not user or int(user["is_active"]) != 1:
                messagebox.showerror("Login Failed", "Invalid credentials or inactive account.")
                return
            self.current_user = user
            self.audit_service.log(user["id"], "LOGIN", f"{username} logged in")
            self.login_view.pack_forget()
            self.main_view = MainView(self, self, user)
            self.main_view.pack(fill="both", expand=True)
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def logout(self):
        if self.current_user:
            self.audit_service.log(self.current_user["id"], "LOGOUT", f"{self.current_user['username']} logged out")
        if hasattr(self, "main_view"):
            self.main_view.destroy()
        self.current_user = None
        self.login_view = LoginView(self, self.handle_login)
        self.login_view.pack(fill="both", expand=True)

    # Role checks and delegates
    def _ensure_schema_updates(self):
        """Apply safe runtime schema updates for backward compatibility."""
        row = self.db.execute(
            """
            SELECT COUNT(*) AS count_col
            FROM information_schema.columns
            WHERE table_schema=%s AND table_name='students' AND column_name='subject'
            """,
            (DB_CONFIG["database"],),
            fetchone=True,
        )
        if int((row or {}).get("count_col", 0)) == 0:
            self.db.execute(
                "ALTER TABLE students ADD COLUMN subject VARCHAR(50) NOT NULL DEFAULT 'DBMS' AFTER department",
                commit=True,
            )

    def _can_write_students(self):
        return self.current_user and self.current_user["role"] in ["admin", "faculty"]

    def fetch_kpis(self):
        return self.analytics_service.kpis() or {}

    def fetch_department_avg(self):
        return self.analytics_service.department_avg() or []

    def fetch_grade_distribution(self):
        return self.analytics_service.grade_distribution() or {}

    def grade_from_marks(self, marks):
        return self.analytics_service.grade_from_marks(marks)

    def fetch_students(self, keyword="", department=""):
        return self.student_service.list_students(keyword=keyword, department=department) or []

    def fetch_my_students(self):
        return self.student_service.get_student_by_user(self.current_user["id"], self.current_user["username"]) or []

    def fetch_departments(self):
        return self.student_service.list_departments() or []

    def fetch_leaderboard(self, limit=100):
        return self.student_service.leaderboard(limit=limit) or []

    def add_student(self, payload):
        if not self._can_write_students():
            raise PermissionError("You do not have permission to add students.")
        self.student_service.add_student(payload["name"], payload["department"], payload["subject"], payload["marks"], payload.get("user_id"))
        self.audit_service.log(self.current_user["id"], "ADD_STUDENT", f"Added {payload['name']}")

    def update_student(self, student_id: int, payload):
        if not self._can_write_students():
            raise PermissionError("You do not have permission to edit students.")
        self.student_service.update_student(
            student_id,
            payload["name"],
            payload["department"],
            payload["subject"],
            payload["marks"],
            payload.get("user_id"),
        )
        self.audit_service.log(self.current_user["id"], "UPDATE_STUDENT", f"Updated student id={student_id}")

    def delete_student(self, student_id: int):
        if not self.current_user or self.current_user["role"] != "admin":
            raise PermissionError("Only admin can delete students.")
        self.student_service.delete_student(student_id)
        self.audit_service.log(self.current_user["id"], "DELETE_STUDENT", f"Deleted student id={student_id}")

    def create_user(self, username: str, password: str, role: str):
        if not self.current_user or self.current_user["role"] != "admin":
            raise PermissionError("Only admin can create users.")
        if not username or not password:
            raise ValueError("Username and password are required.")
        self.auth.create_user(username, password, role)
        self.audit_service.log(self.current_user["id"], "CREATE_USER", f"Created {username} ({role})")

    def fetch_users(self):
        if not self.current_user or self.current_user["role"] != "admin":
            return []
        return self.auth.list_users() or []

    def fetch_audits(self):
        if not self.current_user or self.current_user["role"] != "admin":
            return []
        return self.audit_service.list_logs() or []
