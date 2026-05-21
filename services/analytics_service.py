"""Analytics service for KPI and chart data."""


class AnalyticsService:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def grade_from_marks(marks: float) -> str:
        value = float(marks)
        if value >= 90:
            return "A+"
        if value >= 80:
            return "A"
        if value >= 70:
            return "B"
        if value >= 60:
            return "C"
        if value >= 50:
            return "D"
        return "F"

    def kpis(self):
        return self.db.execute(
            "SELECT COUNT(*) total_students, AVG(marks) avg_marks, MAX(marks) highest, MIN(marks) lowest FROM students",
            fetchone=True,
        )

    def department_avg(self):
        return self.db.execute(
            "SELECT department, ROUND(AVG(marks),2) avg_marks FROM students GROUP BY department ORDER BY avg_marks DESC",
            fetchall=True,
        )

    def grade_distribution(self):
        rows = self.db.execute("SELECT marks FROM students", fetchall=True)
        dist = {"A+": 0, "A": 0, "B": 0, "C": 0, "D": 0, "F": 0}
        for row in rows:
            dist[self.grade_from_marks(row["marks"])] += 1
        return dist
