"""Reusable UI widgets and dialogs."""

import customtkinter as ctk
from tkinter import messagebox

from ui.theme import COLORS, FONT


class Card(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["card"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["border"],
            **kwargs,
        )


class StudentDialog(ctk.CTkToplevel):
    def __init__(self, master, title="Student", data=None, departments=None, subjects=None):
        super().__init__(master)
        self.title(title)
        self.geometry("460x540")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg"])
        self.result = None

        card = Card(self)
        card.pack(fill="both", expand=True, padx=22, pady=22)

        ctk.CTkLabel(card, text=title, font=(FONT, 22, "bold"), text_color=COLORS["text"]).pack(anchor="w", padx=20, pady=(20, 6))

        self.name_var = ctk.StringVar(value=(data or {}).get("name", ""))
        self.department_var = ctk.StringVar(value=(data or {}).get("department", ""))
        self.subject_var = ctk.StringVar(value=(data or {}).get("subject", "DBMS"))
        self.marks_var = ctk.StringVar(value=str((data or {}).get("marks", "")))
        self.user_id_var = ctk.StringVar(value=str((data or {}).get("user_id", "") or ""))

        self._entry(card, "Name", self.name_var)
        ctk.CTkLabel(card, text="Department", font=(FONT, 11), text_color=COLORS["secondary"]).pack(anchor="w", padx=20)
        self.dept_menu = ctk.CTkComboBox(card, values=departments or [""], variable=self.department_var, height=40, corner_radius=12)
        self.dept_menu.pack(fill="x", padx=20, pady=(4, 12))
        ctk.CTkLabel(card, text="Subject", font=(FONT, 11), text_color=COLORS["secondary"]).pack(anchor="w", padx=20)
        self.subject_menu = ctk.CTkComboBox(
            card,
            values=subjects or ["Maths", "DBMS", "DS"],
            variable=self.subject_var,
            height=40,
            corner_radius=12,
        )
        self.subject_menu.pack(fill="x", padx=20, pady=(4, 12))
        self._entry(card, "Marks", self.marks_var)
        self._entry(card, "Linked User ID (optional)", self.user_id_var)

        actions = ctk.CTkFrame(card, fg_color="transparent")
        actions.pack(side="bottom", fill="x", padx=20, pady=(10, 20))
        ctk.CTkButton(actions, text="Cancel", fg_color="#E2E8F0", hover_color="#CBD5E1", text_color=COLORS["text"], command=self.destroy).pack(side="right", padx=6)
        ctk.CTkButton(actions, text="Save", fg_color=COLORS["primary"], hover_color=COLORS["hover"], command=self._save).pack(side="right", padx=6)

        self.grab_set()
        self.focus()

    def _entry(self, parent, label, variable):
        ctk.CTkLabel(parent, text=label, font=(FONT, 11), text_color=COLORS["secondary"]).pack(anchor="w", padx=20)
        ctk.CTkEntry(parent, textvariable=variable, height=40, corner_radius=12).pack(fill="x", padx=20, pady=(4, 12))

    def _save(self):
        try:
            marks = float(self.marks_var.get())
            user_id = self.user_id_var.get().strip()
            self.result = {
                "name": self.name_var.get().strip(),
                "department": self.department_var.get().strip(),
                "subject": self.subject_var.get().strip(),
                "marks": marks,
                "user_id": int(user_id) if user_id else None,
            }
            if not self.result["name"] or not self.result["department"] or not self.result["subject"]:
                raise ValueError("Name, Department and Subject are required.")
            self.destroy()
        except ValueError as exc:
            messagebox.showerror("Validation Error", str(exc))
