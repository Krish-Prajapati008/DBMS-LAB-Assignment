"""Student CRUD and data retrieval service."""

from datetime import datetime


class StudentService:
    def __init__(self, db):
        self.db = db

    def list_students(self, keyword: str = "", department: str = ""):
        query = """
            SELECT id, name, department, subject, marks, user_id, enrolled_at
            FROM students
            WHERE (%s = '' OR name LIKE %s)
              AND (%s = '' OR department = %s)
            ORDER BY id DESC
        """
        return self.db.execute(
            query,
            (keyword, f"%{keyword}%", department, department),
            fetchall=True,
        )

    def get_student_by_user(self, user_id: int, username: str = ""):
        return self.db.execute(
            """
            SELECT id, name, department, subject, marks, user_id, enrolled_at
            FROM students
            WHERE user_id=%s
               OR (%s <> '' AND LOWER(name)=LOWER(%s))
            ORDER BY id DESC
            """,
            (user_id, username, username),
            fetchall=True,
        )

    def add_student(self, name: str, department: str, subject: str, marks: float, user_id=None):
        query = """
            INSERT INTO students (name, department, subject, marks, user_id, enrolled_at)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        return self.db.execute(
            query,
            (name, department, subject, marks, user_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            commit=True,
        )

    def update_student(self, student_id: int, name: str, department: str, subject: str, marks: float, user_id=None):
        self.db.execute(
            "UPDATE students SET name=%s, department=%s, subject=%s, marks=%s, user_id=%s WHERE id=%s",
            (name, department, subject, marks, user_id, student_id),
            commit=True,
        )

    def delete_student(self, student_id: int):
        self.db.execute("DELETE FROM students WHERE id=%s", (student_id,), commit=True)

    def list_departments(self):
        return ["AIML", "CSE", "CST"]

    def leaderboard(self, limit: int = 100):
        return self.db.execute(
            "SELECT name, department, subject, marks FROM students ORDER BY marks DESC, name ASC LIMIT %s",
            (limit,),
            fetchall=True,
        )
