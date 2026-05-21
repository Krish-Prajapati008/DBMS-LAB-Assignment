"""Central design tokens and ttk styles for white enterprise UI."""

import customtkinter as ctk
from tkinter import ttk

COLORS = {
    "primary": "#2563EB",
    "bg": "#F8FAFC",
    "card": "#FFFFFF",
    "border": "#E2E8F0",
    "text": "#0F172A",
    "secondary": "#64748B",
    "hover": "#1D4ED8",
}

FONT = "Segoe UI"


def setup_ctk_theme():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")


def setup_treeview_style(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(
        "SaaS.Treeview",
        background=COLORS["card"],
        foreground=COLORS["text"],
        fieldbackground=COLORS["card"],
        borderwidth=0,
        rowheight=34,
        font=(FONT, 10),
    )
    style.map("SaaS.Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", COLORS["text"])])
    style.configure(
        "SaaS.Treeview.Heading",
        background="#F1F5F9",
        foreground=COLORS["secondary"],
        bordercolor=COLORS["border"],
        relief="flat",
        font=(FONT, 10, "bold"),
    )
    style.map("SaaS.Treeview.Heading", background=[("active", "#E2E8F0")])
