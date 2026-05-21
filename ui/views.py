"""Login and main application views for Student Performance Analyzer."""

from __future__ import annotations

import csv
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from ui.components import Card, StudentDialog
from ui.theme import COLORS, FONT, setup_treeview_style

REMEMBER_FILE = Path(".remember_me")


class LoginView(ctk.CTkFrame):
    def __init__(self, master, on_login):
        super().__init__(master, fg_color=COLORS["bg"])
        self.on_login = on_login
        self.password_hidden = True
        self.remember_var = ctk.BooleanVar(value=True)
        self._build()
        self._load_remembered_username()

    def _build(self):
        self.grid_columnconfigure(0, weight=5)
        self.grid_columnconfigure(1, weight=4)
        self.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(self, fg_color=COLORS["primary"], corner_radius=0)
        left.grid(row=0, column=0, sticky="nsew")
        ctk.CTkLabel(left, text="SPA", font=(FONT, 42, "bold"), text_color="white").pack(anchor="w", padx=60, pady=(80, 8))
        ctk.CTkLabel(left, text="Student Performance Analyzer", font=(FONT, 28, "bold"), text_color="white").pack(anchor="w", padx=60)
        ctk.CTkLabel(left, text="", font=(FONT, 15), text_color="#DBEAFE").pack(anchor="w", padx=60, pady=20)

        right = ctk.CTkFrame(self, fg_color=COLORS["bg"], corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew")
        card = Card(right, width=450, height=480)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        ctk.CTkLabel(card, text="Welcome back", font=(FONT, 30, "bold"), text_color=COLORS["text"]).pack(anchor="w", padx=30, pady=(36, 4))
        ctk.CTkLabel(card, text="Sign in to continue", font=(FONT, 13), text_color=COLORS["secondary"]).pack(anchor="w", padx=30)

        self.username_var = ctk.StringVar()
        self.password_var = ctk.StringVar()

        self._entry(card, "Username", self.username_var)
        self.password_entry = self._entry(card, "Password", self.password_var, show="*")

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=30, pady=(4, 8))
        ctk.CTkCheckBox(row, text="Remember me", variable=self.remember_var, text_color=COLORS["secondary"], font=(FONT, 11), checkbox_width=16, checkbox_height=16).pack(side="left")
        ctk.CTkButton(row, text="Show", width=64, height=28, corner_radius=10, fg_color="#E2E8F0", hover_color="#CBD5E1", text_color=COLORS["text"], command=self._toggle_password).pack(side="right")

        ctk.CTkButton(card, text="Login", height=46, corner_radius=12, fg_color=COLORS["primary"], hover_color=COLORS["hover"], command=self._login).pack(fill="x", padx=30, pady=(8, 18))

    def _entry(self, parent, label, variable, show=None):
        ctk.CTkLabel(parent, text=label, font=(FONT, 11), text_color=COLORS["secondary"]).pack(anchor="w", padx=30, pady=(16, 4))
        entry = ctk.CTkEntry(parent, textvariable=variable, height=44, corner_radius=12, border_color=COLORS["border"], show=show)
        entry.pack(fill="x", padx=30)
        return entry

    def _toggle_password(self):
        self.password_hidden = not self.password_hidden
        self.password_entry.configure(show="*" if self.password_hidden else "")

    def _load_remembered_username(self):
        if REMEMBER_FILE.exists():
            self.username_var.set(REMEMBER_FILE.read_text(encoding="utf-8").strip())

    def _persist_remembered_username(self):
        if self.remember_var.get() and self.username_var.get().strip():
            REMEMBER_FILE.write_text(self.username_var.get().strip(), encoding="utf-8")
        elif REMEMBER_FILE.exists():
            REMEMBER_FILE.unlink()

    def _login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()
        if not username or not password:
            messagebox.showwarning("Validation", "Please enter username and password.")
            return
        self._persist_remembered_username()
        self.on_login(username, password)


class MainView(ctk.CTkFrame):
    NAV = ["Dashboard", "Students", "Analytics", "Leaderboard", "Users", "Audit Logs", "Export", "Settings", "Logout"]

    def __init__(self, master, controller, user):
        super().__init__(master, fg_color=COLORS["bg"])
        self.controller = controller
        self.user = user
        self.current_page = None
        self.student_rows = []
        self.selected_student = None
        self._build_layout()
        self.show_page("Dashboard")

    def _build_layout(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(1, weight=1)

        top = ctk.CTkFrame(self, fg_color=COLORS["card"], border_width=1, border_color=COLORS["border"], corner_radius=0, height=72)
        top.grid(row=0, column=0, columnspan=2, sticky="nsew")
        top.grid_propagate(False)
        top.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(top, text="Student Performance Analyzer", text_color=COLORS["text"], font=(FONT, 20, "bold")).grid(row=0, column=0, padx=22)
        self.search_var = ctk.StringVar()
        ctk.CTkEntry(top, textvariable=self.search_var, placeholder_text="Search students...", height=38, corner_radius=12, width=260).grid(row=0, column=1, sticky="w", padx=20)
        ctk.CTkButton(top, text="Search", width=90, height=36, corner_radius=10, command=self._search_students).grid(row=0, column=1, padx=(288, 0), sticky="w")
        ctk.CTkLabel(top, text=f"{self.user['username']} ({self.user['role']})", text_color=COLORS["secondary"], font=(FONT, 12)).grid(row=0, column=2, padx=22)

        sidebar = ctk.CTkFrame(self, width=230, fg_color=COLORS["card"], border_width=1, border_color=COLORS["border"], corner_radius=0)
        sidebar.grid(row=1, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        self.sidebar = sidebar

        self.body = ctk.CTkFrame(self, fg_color=COLORS["bg"], corner_radius=0)
        self.body.grid(row=1, column=1, sticky="nsew", padx=20, pady=20)
        self.body.grid_rowconfigure(0, weight=1)
        self.body.grid_columnconfigure(0, weight=1)

        for item in self.NAV:
            if self.user["role"] == "faculty" and item in ["Users", "Audit Logs"]:
                continue
            if self.user["role"] == "student" and item not in ["Dashboard", "Students", "Analytics", "Leaderboard", "Export", "Settings", "Logout"]:
                continue
            ctk.CTkButton(
                sidebar,
                text=item,
                height=42,
                corner_radius=12,
                fg_color="#EFF6FF" if item == "Dashboard" else "transparent",
                text_color=COLORS["text"],
                hover_color="#DBEAFE",
                command=lambda x=item: self.show_page(x),
            ).pack(fill="x", padx=14, pady=6)

        setup_treeview_style(self)

    def show_page(self, page):
        if page == "Logout":
            self.controller.logout()
            return
        for child in self.body.winfo_children():
            child.destroy()
        self.current_page = page
        {
            "Dashboard": self._page_dashboard,
            "Students": self._page_students,
            "Analytics": self._page_analytics,
            "Leaderboard": self._page_leaderboard,
            "Users": self._page_users,
            "Audit Logs": self._page_audit,
            "Export": self._page_export,
            "Settings": self._page_settings,
        }.get(page, self._page_dashboard)()

    def _kpi_card(self, parent, title, value):
        card = Card(parent)
        ctk.CTkLabel(card, text=title, text_color=COLORS["secondary"], font=(FONT, 12)).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(card, text=value, text_color=COLORS["text"], font=(FONT, 26, "bold")).pack(anchor="w", padx=16, pady=(0, 14))
        return card

    def _page_dashboard(self):
        frame = ctk.CTkFrame(self.body, fg_color="transparent")
        frame.grid(sticky="nsew")
        frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        kpis = self.controller.fetch_kpis()
        data = [
            ("Total Students", str(kpis.get("total_students") or 0)),
            ("Average Marks", f"{float(kpis.get('avg_marks') or 0):.2f}"),
            ("Highest", f"{float(kpis.get('highest') or 0):.2f}"),
            ("Lowest", f"{float(kpis.get('lowest') or 0):.2f}"),
        ]
        for i, item in enumerate(data):
            self._kpi_card(frame, *item).grid(row=0, column=i, padx=8, pady=8, sticky="nsew")

        top3 = Card(frame)
        top3.grid(row=1, column=0, columnspan=4, padx=8, pady=8, sticky="nsew")
        ctk.CTkLabel(top3, text="Top 3 Students", font=(FONT, 18, "bold"), text_color=COLORS["text"]).pack(anchor="w", padx=18, pady=(16, 8))
        for idx, row in enumerate(self.controller.fetch_leaderboard(limit=3), start=1):
            ctk.CTkLabel(top3, text=f"#{idx}  {row['name']}  |  {row['department']}  |  {float(row['marks']):.2f}", text_color=COLORS["secondary"], font=(FONT, 12)).pack(anchor="w", padx=18, pady=2)

    def _build_table(self, parent, columns):
        tree = ttk.Treeview(parent, columns=columns, show="headings", style="SaaS.Treeview")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor="center")
        tree.pack(fill="both", expand=True, padx=14, pady=14)
        return tree

    def _fill_table(self, table, rows):
        table.delete(*table.get_children())
        for row in rows:
            table.insert("", "end", values=[row.get(c) for c in table["columns"]])

    def _page_students(self):
        frame = Card(self.body)
        frame.grid(sticky="nsew")
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(frame, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 0))
        self.filter_department = ctk.StringVar(value="All")
        departments = ["All"] + self.controller.fetch_departments()
        ctk.CTkComboBox(top, values=departments, width=190, command=lambda _: self.load_students(), variable=self.filter_department).pack(side="left", padx=6)

        if self.user["role"] in ["admin", "faculty"]:
            ctk.CTkButton(top, text="Add", width=80, command=self._add_student).pack(side="right", padx=4)
            ctk.CTkButton(top, text="Edit", width=80, command=self._edit_student).pack(side="right", padx=4)
            ctk.CTkButton(top, text="Delete", width=80, command=self._delete_student).pack(side="right", padx=4)

        table_host = ctk.CTkFrame(frame, fg_color="transparent")
        table_host.grid(row=1, column=0, sticky="nsew", padx=6, pady=(4, 10))

        self.students_table = self._build_table(table_host, ["id", "name", "department", "subject", "marks", "user_id", "enrolled_at"])
        self.students_table.bind("<<TreeviewSelect>>", self._on_student_select)
        self.load_students()

    def load_students(self):
        dept = self.filter_department.get() if hasattr(self, "filter_department") else ""
        dept = "" if dept == "All" else dept
        rows = self.controller.fetch_students(keyword=self.search_var.get().strip(), department=dept)
        if self.user["role"] == "student":
            rows = self.controller.fetch_my_students()
        self.student_rows = rows
        self._fill_table(self.students_table, rows)

    def _on_student_select(self, _):
        items = self.students_table.selection()
        if not items:
            self.selected_student = None
            return
        sid = int(self.students_table.item(items[0], "values")[0])
        self.selected_student = next((r for r in self.student_rows if int(r["id"]) == sid), None)

    def _open_student_dialog(self, title, data=None):
        dialog = StudentDialog(
            self,
            title=title,
            data=data,
            departments=self.controller.fetch_departments() or [""],
            subjects=["Maths", "DBMS", "DS"],
        )
        self.wait_window(dialog)
        return dialog.result

    def _add_student(self):
        payload = self._open_student_dialog("Add Student")
        if payload:
            self.controller.add_student(payload)
            self.load_students()

    def _edit_student(self):
        if not self.selected_student:
            messagebox.showwarning("Select", "Please select a student row first.")
            return
        payload = self._open_student_dialog("Edit Student", self.selected_student)
        if payload:
            self.controller.update_student(int(self.selected_student["id"]), payload)
            self.load_students()

    def _delete_student(self):
        if self.user["role"] != "admin":
            messagebox.showwarning("Access denied", "Only admin can delete students.")
            return
        if not self.selected_student:
            messagebox.showwarning("Select", "Please select a student row first.")
            return
        if messagebox.askyesno("Confirm", "Delete selected student?"):
            self.controller.delete_student(int(self.selected_student["id"]))
            self.load_students()

    def _page_analytics(self):
        frame = Card(self.body)
        frame.grid(sticky="nsew")
        frame.grid_columnconfigure((0, 1), weight=1)

        fig = Figure(figsize=(8, 4), dpi=100)
        ax1 = fig.add_subplot(121)
        ax2 = fig.add_subplot(122)

        dept = self.controller.fetch_department_avg()
        ax1.bar([r["department"] for r in dept], [float(r["avg_marks"]) for r in dept], color="#60A5FA")
        ax1.set_title("Department Avg")
        ax1.tick_params(axis="x", rotation=30)

        dist = self.controller.fetch_grade_distribution()
        ax2.pie(dist.values(), labels=dist.keys(), autopct="%1.0f%%", colors=["#2563EB", "#3B82F6", "#60A5FA", "#93C5FD", "#BFDBFE", "#DBEAFE"])
        ax2.set_title("Grade Distribution")

        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def _page_leaderboard(self):
        frame = Card(self.body)
        frame.grid(sticky="nsew")
        table = self._build_table(frame, ["rank", "name", "department", "marks", "grade"])
        rows = []
        for idx, row in enumerate(self.controller.fetch_leaderboard(limit=100), start=1):
            rows.append(
                {
                    "rank": idx,
                    "name": row["name"],
                    "department": row["department"],
                    "marks": float(row["marks"]),
                    "grade": self.controller.grade_from_marks(row["marks"]),
                }
            )
        self._fill_table(table, rows)

    def _page_users(self):
        if self.user["role"] != "admin":
            self._access_denied()
            return
        frame = Card(self.body)
        frame.grid(sticky="nsew")

        row = ctk.CTkFrame(frame, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=12)
        self.new_user = ctk.StringVar()
        self.new_pass = ctk.StringVar()
        self.new_role = ctk.StringVar(value="student")
        ctk.CTkEntry(row, textvariable=self.new_user, placeholder_text="username", width=180).pack(side="left", padx=5)
        ctk.CTkEntry(row, textvariable=self.new_pass, placeholder_text="password", show="*", width=180).pack(side="left", padx=5)
        ctk.CTkComboBox(row, values=["admin", "faculty", "student"], variable=self.new_role, width=140).pack(side="left", padx=5)
        ctk.CTkButton(row, text="Create User", command=self._create_user).pack(side="left", padx=5)

        table = self._build_table(frame, ["id", "username", "role", "is_active", "created_at"])
        self._fill_table(table, self.controller.fetch_users())

    def _create_user(self):
        self.controller.create_user(self.new_user.get().strip(), self.new_pass.get().strip(), self.new_role.get())
        self.show_page("Users")

    def _page_audit(self):
        if self.user["role"] != "admin":
            self._access_denied()
            return
        frame = Card(self.body)
        frame.grid(sticky="nsew")
        table = self._build_table(frame, ["id", "username", "action", "details", "timestamp"])
        self._fill_table(table, self.controller.fetch_audits())

    def _page_export(self):
        frame = Card(self.body)
        frame.grid(sticky="nsew")
        ctk.CTkLabel(frame, text="Export", font=(FONT, 22, "bold"), text_color=COLORS["text"]).pack(anchor="w", padx=16, pady=(16, 6))
        ctk.CTkLabel(frame, text="Export student dataset to CSV with a single click.", font=(FONT, 12), text_color=COLORS["secondary"]).pack(anchor="w", padx=16)
        ctk.CTkButton(frame, text="Export Students CSV", width=190, command=self._export_csv).pack(anchor="w", padx=16, pady=16)

    def _export_csv(self):
        rows = self.controller.fetch_students() if self.user["role"] != "student" else self.controller.fetch_my_students()
        if not rows:
            messagebox.showwarning("Export", "No data available.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(rows[0].keys())
            for row in rows:
                writer.writerow(row.values())
        messagebox.showinfo("Export", "CSV exported successfully.")

    def _page_settings(self):
        frame = Card(self.body)
        frame.grid(sticky="nsew")
        ctk.CTkLabel(frame, text="Settings", font=(FONT, 22, "bold"), text_color=COLORS["text"]).pack(anchor="w", padx=16, pady=(16, 8))
        ctk.CTkLabel(frame, text="Theme locked to enterprise light mode.", text_color=COLORS["secondary"], font=(FONT, 12)).pack(anchor="w", padx=16)

    def _search_students(self):
        if self.current_page != "Students":
            self.show_page("Students")
        else:
            self.load_students()

    def _access_denied(self):
        frame = Card(self.body)
        frame.grid(sticky="nsew")
        ctk.CTkLabel(frame, text="Access Denied", font=(FONT, 26, "bold"), text_color=COLORS["text"]).pack(anchor="center", pady=(80, 6))
        ctk.CTkLabel(frame, text="You do not have permission for this module.", text_color=COLORS["secondary"], font=(FONT, 13)).pack(anchor="center")
