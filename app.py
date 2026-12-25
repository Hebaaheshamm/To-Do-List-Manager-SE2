"""Modern Tkinter dashboard for the To-Do List Manager."""

import csv
import sqlite3
import tkinter as tk
from datetime import date
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from database import PRIORITIES, TaskRepository

COLORS = {
    "page": "#F4F6FA",
    "panel": "#FFFFFF",
    "sidebar": "#17263D",
    "sidebar_hover": "#223754",
    "accent": "#4D73E8",
    "accent_hover": "#3C61D1",
    "ink": "#1C2A3A",
    "muted": "#7D8998",
    "line": "#E7ECF2",
    "soft_blue": "#EEF2FF",
    "green": "#25896D",
    "green_bg": "#E9F6F1",
    "amber": "#A66A14",
    "amber_bg": "#FFF4DF",
    "red": "#C44955",
    "red_bg": "#FFF0F1",
    "white": "#FFFFFF",
}
FONT = "Segoe UI"


class TodoListApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.repo = TaskRepository()
        self.visible_tasks: list[dict] = []
        self.status_var = tk.StringVar(value="All")
        self.priority_filter_var = tk.StringVar(value="All priorities")
        self.search_var = tk.StringVar()

        root.title("To-Do List Manager")
        root.geometry(f"1220x{min(800, max(680, root.winfo_screenheight() - 90))}")
        root.minsize(980, 680)
        root.configure(bg=COLORS["page"])
        self._configure_styles()
        self._build_layout()
        self.today = date.today()
        self._refresh()
        self.root.after(60000, self._check_date)

    def _check_date(self) -> None:
        if date.today() != self.today:
            self._refresh()
        self.root.after(60000, self._check_date)

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "TEntry",
            padding=(10, 9),
            fieldbackground=COLORS["panel"],
            foreground=COLORS["ink"],
            bordercolor=COLORS["line"],
            lightcolor=COLORS["line"],
            darkcolor=COLORS["line"],
        )
        style.configure(
            "TCombobox",
            padding=(9, 8),
            fieldbackground=COLORS["panel"],
            foreground=COLORS["ink"],
            bordercolor=COLORS["line"],
            lightcolor=COLORS["line"],
            darkcolor=COLORS["line"],
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", COLORS["panel"])],
            selectbackground=[("readonly", COLORS["panel"])],
            selectforeground=[("readonly", COLORS["ink"])],
        )
        style.configure(
            "Vertical.TScrollbar",
            background=COLORS["page"],
            troughcolor=COLORS["page"],
            bordercolor=COLORS["page"],
            arrowcolor=COLORS["muted"],
        )

    def _build_layout(self) -> None:
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        self._build_sidebar()

        self.content = tk.Frame(self.root, bg=COLORS["page"])
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(3, weight=1)
        self._build_header()
        self._build_quick_add()
        self._build_summary()
        self._build_task_area()

    def _build_sidebar(self) -> None:
        sidebar = tk.Frame(self.root, bg=COLORS["sidebar"], width=228)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        brand = tk.Frame(sidebar, bg=COLORS["sidebar"])
        brand.pack(fill="x", padx=20, pady=(26, 36))
        mark = tk.Label(
            brand,
            text="✓",
            font=(FONT, 17, "bold"),
            bg=COLORS["accent"],
            fg=COLORS["white"],
            width=2,
            height=1,
        )
        mark.pack(side="left", padx=(0, 10))
        brand_text = tk.Frame(brand, bg=COLORS["sidebar"])
        brand_text.pack(side="left")
        tk.Label(
            brand_text,
            text="TASKFLOW",
            font=(FONT, 13, "bold"),
            bg=COLORS["sidebar"],
            fg=COLORS["white"],
        ).pack(anchor="w")
        tk.Label(
            brand_text,
            text="PERSONAL PLANNER",
            font=(FONT, 7, "bold"),
            bg=COLORS["sidebar"],
            fg="#95A6BC",
        ).pack(anchor="w", pady=(1, 0))

        tk.Label(
            sidebar, text="WORKSPACE", font=(FONT, 8, "bold"), bg=COLORS["sidebar"], fg="#91A0B5"
        ).pack(anchor="w", padx=22, pady=(0, 10))
        self.nav_buttons: dict[str, tk.Button] = {}
        for label, status, symbol in (
            ("All tasks", "All", "▦"),
            ("Active", "Active", "◷"),
            ("Completed", "Completed", "✓"),
        ):
            button = tk.Button(
                sidebar,
                text=f"  {symbol}   {label}",
                anchor="w",
                bd=0,
                font=(FONT, 10, "bold"),
                padx=12,
                pady=11,
                bg=COLORS["sidebar"],
                fg="#CBD5E1",
                activebackground=COLORS["sidebar_hover"],
                activeforeground=COLORS["white"],
                command=lambda value=status: self._set_status(value),
            )
            button.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[status] = button

        separator = tk.Frame(sidebar, bg="#34445B", height=1)
        separator.pack(fill="x", padx=20, pady=24)
        tk.Label(
            sidebar,
            text="YOUR DAY, ORGANIZED",
            font=(FONT, 8, "bold"),
            bg=COLORS["sidebar"],
            fg="#91A0B5",
        ).pack(anchor="w", padx=22)
        tk.Label(
            sidebar,
            text="Small steps add up.\nKeep your next task clear\nand your priorities visible.",
            justify="left",
            font=(FONT, 9),
            bg=COLORS["sidebar"],
            fg="#C1CBDA",
        ).pack(anchor="w", padx=22, pady=(10, 0))

        bottom = tk.Frame(sidebar, bg=COLORS["sidebar"])
        bottom.pack(side="bottom", fill="x", padx=12, pady=18)
        tk.Button(
            bottom,
            text="⇩   Export current view",
            anchor="w",
            bd=0,
            font=(FONT, 9, "bold"),
            padx=10,
            pady=10,
            bg=COLORS["sidebar_hover"],
            fg=COLORS["white"],
            activebackground="#304967",
            activeforeground=COLORS["white"],
            command=self._export_csv,
        ).pack(fill="x")
        self._update_nav()

    def _build_header(self) -> None:
        header = tk.Frame(self.content, bg=COLORS["page"])
        header.grid(row=0, column=0, sticky="ew", padx=34, pady=(27, 17))
        header.grid_columnconfigure(0, weight=1)
        title_block = tk.Frame(header, bg=COLORS["page"])
        title_block.grid(row=0, column=0, sticky="w")
        tk.Label(
            title_block, text="Your tasks", font=(FONT, 24, "bold"), bg=COLORS["page"], fg=COLORS["ink"]
        ).pack(anchor="w")
        tk.Label(
            title_block,
            text="A clear view of what needs your attention.",
            font=(FONT, 10),
            bg=COLORS["page"],
            fg=COLORS["muted"],
        ).pack(anchor="w", pady=(4, 0))
        date_card = tk.Frame(
            header,
            bg=COLORS["panel"],
            highlightthickness=1,
            highlightbackground=COLORS["line"],
            padx=13,
            pady=8,
        )
        date_card.grid(row=0, column=1, sticky="e")
        tk.Label(
            date_card, text="TODAY", font=(FONT, 7, "bold"), bg=COLORS["panel"], fg=COLORS["muted"]
        ).pack(anchor="e")
        self.today_text = tk.StringVar()
        tk.Label(
            date_card,
            textvariable=self.today_text,
            font=(FONT, 10, "bold"),
            bg=COLORS["panel"],
            fg=COLORS["ink"],
        ).pack(anchor="e", pady=(2, 0))

    def _build_quick_add(self) -> None:
        wrap = tk.Frame(
            self.content, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["line"]
        )
        wrap.grid(row=1, column=0, sticky="ew", padx=34)
        wrap.grid_columnconfigure(0, weight=1)
        inner = tk.Frame(wrap, bg=COLORS["panel"])
        inner.pack(fill="x", padx=18, pady=14)
        inner.grid_columnconfigure(0, weight=1)
        tk.Label(
            inner, text="QUICK ADD", font=(FONT, 8, "bold"), bg=COLORS["panel"], fg=COLORS["muted"]
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))
        row = tk.Frame(inner, bg=COLORS["panel"])
        row.grid(row=1, column=0, sticky="ew")
        row.grid_columnconfigure(0, weight=1)
        self.quick_title_var = tk.StringVar()
        self.quick_title = ttk.Entry(row, textvariable=self.quick_title_var, font=(FONT, 10))
        self.quick_title.grid(row=0, column=0, sticky="ew", padx=(0, 9))
        self.quick_title.bind("<Return>", lambda _event: self._quick_add())
        self.quick_due_var = tk.StringVar()
        due_box = tk.Frame(
            row, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["line"]
        )
        due_box.grid(row=0, column=1, padx=(0, 9))
        tk.Label(due_box, text="◷", font=(FONT, 10), bg=COLORS["panel"], fg=COLORS["muted"]).pack(
            side="left", padx=(9, 2)
        )
        self.quick_due_entry = tk.Entry(
            due_box,
            textvariable=self.quick_due_var,
            width=12,
            bd=0,
            relief="flat",
            font=(FONT, 9),
            bg=COLORS["panel"],
            fg=COLORS["ink"],
            insertbackground=COLORS["ink"],
        )
        self.quick_due_entry.pack(side="left", padx=(2, 9), pady=10)
        self.quick_priority_var = tk.StringVar(value="Medium")
        ttk.Combobox(
            row,
            textvariable=self.quick_priority_var,
            values=PRIORITIES,
            state="readonly",
            width=10,
            font=(FONT, 9),
        ).grid(row=0, column=2, padx=(0, 9))
        self._button(row, "+  Add task", self._quick_add, primary=True).grid(row=0, column=3, sticky="e")
        tk.Label(
            inner,
            text="Title required   •   Due date optional (YYYY-MM-DD)   •   Use Edit for notes",
            font=(FONT, 8),
            bg=COLORS["panel"],
            fg=COLORS["muted"],
        ).grid(row=2, column=0, sticky="w", pady=(7, 0))

    def _build_summary(self) -> None:
        row = tk.Frame(self.content, bg=COLORS["page"])
        row.grid(row=2, column=0, sticky="ew", padx=34, pady=(15, 17))
        for i in range(3):
            row.grid_columnconfigure(i, weight=1, uniform="summary")
        self.stat_values: dict[str, tk.Label] = {}
        specs = (
            ("active", "OPEN TASKS", "◷", COLORS["accent"], COLORS["soft_blue"]),
            ("completed", "COMPLETED", "✓", COLORS["green"], COLORS["green_bg"]),
            ("overdue", "PAST DUE", "!", COLORS["red"], COLORS["red_bg"]),
        )
        for i, (key, label, symbol, accent, icon_bg) in enumerate(specs):
            card = tk.Frame(
                row, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["line"]
            )
            card.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 7, 7 if i < 2 else 0))
            content = tk.Frame(card, bg=COLORS["panel"])
            content.pack(fill="x", padx=15, pady=13)
            icon = tk.Label(
                content, text=symbol, font=(FONT, 11, "bold"), bg=icon_bg, fg=accent, width=3, height=1
            )
            icon.pack(side="left", padx=(0, 11))
            labels = tk.Frame(content, bg=COLORS["panel"])
            labels.pack(side="left", fill="x", expand=True)
            tk.Label(
                labels, text=label, font=(FONT, 8, "bold"), bg=COLORS["panel"], fg=COLORS["muted"]
            ).pack(anchor="w")
            value = tk.Label(
                labels, text="0", font=(FONT, 18, "bold"), bg=COLORS["panel"], fg=COLORS["ink"]
            )
            value.pack(anchor="w", pady=(1, 0))
            self.stat_values[key] = value

    def _build_task_area(self) -> None:
        area = tk.Frame(self.content, bg=COLORS["page"])
        area.grid(row=3, column=0, sticky="nsew", padx=34, pady=(0, 25))
        area.grid_columnconfigure(0, weight=1)
        area.grid_rowconfigure(2, weight=1)

        top = tk.Frame(area, bg=COLORS["page"])
        top.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        top.grid_columnconfigure(0, weight=1)
        self.list_heading = tk.Label(
            top, text="All tasks", font=(FONT, 14, "bold"), bg=COLORS["page"], fg=COLORS["ink"]
        )
        self.list_heading.grid(row=0, column=0, sticky="w")
        self.result_count = tk.Label(
            top, text="0 tasks", font=(FONT, 9), bg=COLORS["page"], fg=COLORS["muted"]
        )
        self.result_count.grid(row=0, column=1, sticky="e")

        filters = tk.Frame(area, bg=COLORS["page"])
        filters.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        filters.grid_columnconfigure(0, weight=1)
        search_box = tk.Frame(
            filters, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["line"]
        )
        search_box.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        tk.Label(search_box, text="⌕", font=(FONT, 16), bg=COLORS["panel"], fg=COLORS["muted"]).pack(
            side="left", padx=(10, 5)
        )
        search = tk.Entry(
            search_box,
            textvariable=self.search_var,
            bd=0,
            relief="flat",
            font=(FONT, 10),
            bg=COLORS["panel"],
            fg=COLORS["ink"],
            insertbackground=COLORS["ink"],
        )
        search.pack(side="left", fill="x", expand=True, padx=(0, 10), pady=12)
        self.search_var.trace_add("write", lambda *_: self._refresh())
        priority = ttk.Combobox(
            filters,
            textvariable=self.priority_filter_var,
            values=("All priorities", *PRIORITIES),
            state="readonly",
            width=16,
            font=(FONT, 9),
        )
        priority.grid(row=0, column=1, sticky="e")
        priority.bind("<<ComboboxSelected>>", lambda _event: self._refresh())

        list_shell = tk.Frame(area, bg=COLORS["page"])
        list_shell.grid(row=2, column=0, sticky="nsew")
        list_shell.grid_columnconfigure(0, weight=1)
        list_shell.grid_rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(list_shell, bg=COLORS["page"], highlightthickness=0, bd=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(list_shell, orient="vertical", command=self.canvas.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.cards_frame = tk.Frame(self.canvas, bg=COLORS["page"])
        self.cards_window = self.canvas.create_window((0, 0), window=self.cards_frame, anchor="nw")
        self.cards_frame.bind(
            "<Configure>", lambda _event: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.bind(
            "<Configure>", lambda event: self.canvas.itemconfigure(self.cards_window, width=event.width)
        )
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _button(self, parent, text, command, primary=False):
        background = COLORS["accent"] if primary else COLORS["soft_blue"]
        foreground = COLORS["white"] if primary else COLORS["accent"]
        active = COLORS["accent_hover"] if primary else "#E2E9FF"
        return tk.Button(
            parent,
            text=text,
            command=command,
            bd=0,
            relief="flat",
            cursor="hand2",
            font=(FONT, 9, "bold"),
            padx=14,
            pady=10,
            bg=background,
            fg=foreground,
            activebackground=active,
            activeforeground=foreground,
        )

    def _set_status(self, value: str) -> None:
        self.status_var.set(value)
        self._refresh()

    def _update_nav(self) -> None:
        for status, button in self.nav_buttons.items():
            active = self.status_var.get() == status
            button.configure(
                bg=COLORS["sidebar_hover"] if active else COLORS["sidebar"],
                fg=COLORS["white"] if active else "#CBD5E1",
                activebackground=COLORS["sidebar_hover"],
            )

    def _valid_task_values(self, title: str, description: str, due_text: str, priority: str):
        title = title.strip()
        if not title:
            messagebox.showerror("Add a task", "Enter a task title first.", parent=self.root)
            return None
        due = due_text.strip()
        if due:
            try:
                if date.fromisoformat(due).isoformat() != due:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Check the due date", "Use a real date in YYYY-MM-DD format.", parent=self.root
                )
                return None
        if priority not in PRIORITIES:
            messagebox.showerror("Check the priority", "Choose Low, Medium, or High.", parent=self.root)
            return None
        return title, description.strip(), due or None, priority

    def _quick_add(self) -> None:
        values = self._valid_task_values(
            self.quick_title_var.get(), "", self.quick_due_var.get(), self.quick_priority_var.get()
        )
        if values is None:
            return
        try:
            self.repo.add(*values)
        except sqlite3.Error as exc:
            messagebox.showerror("Could not add task", str(exc), parent=self.root)
            return
        self.quick_title_var.set("")
        self.quick_due_var.set("")
        self.quick_priority_var.set("Medium")
        self._refresh()
        self.quick_title.focus_set()

    def _open_editor(self, task: dict) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit task")
        dialog.configure(bg=COLORS["page"])
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.minsize(500, 540)
        dialog.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - 500) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - 540) // 2
        dialog.geometry(f"+{max(0, x)}+{max(0, y)}")

        body = tk.Frame(
            dialog, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["line"]
        )
        body.pack(fill="both", expand=True, padx=18, pady=18)
        inner = tk.Frame(body, bg=COLORS["panel"])
        inner.pack(fill="both", expand=True, padx=20, pady=18)
        tk.Label(
            inner, text="Edit task", font=(FONT, 19, "bold"), bg=COLORS["panel"], fg=COLORS["ink"]
        ).pack(anchor="w")
        tk.Label(
            inner,
            text="Update the details below and save your changes.",
            font=(FONT, 9),
            bg=COLORS["panel"],
            fg=COLORS["muted"],
        ).pack(anchor="w", pady=(3, 18))

        title_var = tk.StringVar(value=task["title"])
        due_var = tk.StringVar(value=task["due_date"] or "")
        priority_var = tk.StringVar(value=task["priority"])
        self._dialog_label(inner, "TASK TITLE")
        title_entry = ttk.Entry(inner, textvariable=title_var, font=(FONT, 10))
        title_entry.pack(fill="x", pady=(6, 13))
        self._dialog_label(inner, "DESCRIPTION")
        description = tk.Text(
            inner,
            height=5,
            wrap="word",
            font=(FONT, 10),
            bg=COLORS["panel"],
            fg=COLORS["ink"],
            relief="solid",
            borderwidth=1,
            highlightthickness=1,
            highlightbackground=COLORS["line"],
            padx=9,
            pady=8,
            insertbackground=COLORS["ink"],
        )
        description.pack(fill="x", pady=(6, 13))
        description.insert("1.0", task["description"])

        details = tk.Frame(inner, bg=COLORS["panel"])
        details.pack(fill="x")
        details.grid_columnconfigure(0, weight=1)
        details.grid_columnconfigure(1, weight=1)
        due_column = tk.Frame(details, bg=COLORS["panel"])
        due_column.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self._dialog_label(due_column, "DUE DATE (YYYY-MM-DD)")
        ttk.Entry(due_column, textvariable=due_var, font=(FONT, 10)).pack(fill="x", pady=(6, 0))
        priority_column = tk.Frame(details, bg=COLORS["panel"])
        priority_column.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        self._dialog_label(priority_column, "PRIORITY")
        ttk.Combobox(
            priority_column,
            textvariable=priority_var,
            values=PRIORITIES,
            state="readonly",
            font=(FONT, 10),
        ).pack(fill="x", pady=(6, 0))

        actions = tk.Frame(inner, bg=COLORS["panel"])
        actions.pack(fill="x", side="bottom", pady=(20, 0))
        tk.Button(
            actions,
            text="Cancel",
            command=dialog.destroy,
            bd=0,
            font=(FONT, 9, "bold"),
            padx=15,
            pady=10,
            bg=COLORS["page"],
            fg=COLORS["muted"],
            activebackground="#E9EDF3",
        ).pack(side="right", padx=(8, 0))

        def save_edit() -> None:
            values = self._valid_task_values(
                title_var.get(), description.get("1.0", "end-1c"), due_var.get(), priority_var.get()
            )
            if values is None:
                return
            try:
                self.repo.update(task["id"], *values)
            except sqlite3.Error as exc:
                messagebox.showerror("Could not update task", str(exc), parent=dialog)
                return
            dialog.destroy()
            self._refresh()

        self._button(actions, "Save changes", save_edit, primary=True).pack(side="right")
        title_entry.focus_set()
        dialog.bind("<Escape>", lambda _event: dialog.destroy())
        dialog.bind("<Control-Return>", lambda _event: save_edit())

    def _dialog_label(self, parent, text: str) -> None:
        tk.Label(parent, text=text, font=(FONT, 8, "bold"), bg=COLORS["panel"], fg=COLORS["muted"]).pack(
            anchor="w"
        )

    def _priority_colors(self, priority: str) -> tuple[str, str]:
        return {
            "High": (COLORS["red_bg"], COLORS["red"]),
            "Medium": (COLORS["amber_bg"], COLORS["amber"]),
            "Low": (COLORS["green_bg"], COLORS["green"]),
        }.get(priority, (COLORS["soft_blue"], COLORS["accent"]))

    def _task_card(self, task: dict) -> None:
        completed = bool(task["is_completed"])
        due = task["due_date"]
        overdue = bool(due and due < self.today.isoformat() and not completed)
        card = tk.Frame(
            self.cards_frame,
            bg=COLORS["panel"],
            highlightthickness=1,
            highlightbackground=COLORS["line"],
        )
        card.pack(fill="x", pady=(0, 8))
        body = tk.Frame(card, bg=COLORS["panel"])
        body.pack(fill="x", padx=14, pady=12)

        check_text = "✓" if completed else "○"
        check_bg = COLORS["green_bg"] if completed else COLORS["panel"]
        check_fg = COLORS["green"] if completed else COLORS["muted"]
        tk.Button(
            body,
            text=check_text,
            command=lambda item=task: self._toggle(item),
            font=(FONT, 14, "bold"),
            width=2,
            height=1,
            bd=0,
            relief="flat",
            cursor="hand2",
            bg=check_bg,
            fg=check_fg,
            activebackground=check_bg,
            activeforeground=check_fg,
        ).grid(row=0, column=0, rowspan=2, sticky="n", padx=(0, 12))

        text_area = tk.Frame(body, bg=COLORS["panel"])
        text_area.grid(row=0, column=1, rowspan=2, sticky="ew")
        body.grid_columnconfigure(1, weight=1)
        title_font = (FONT, 10, "bold", "overstrike") if completed else (FONT, 10, "bold")
        tk.Label(
            text_area,
            text=task["title"][:100] + ("…" if len(task["title"]) > 100 else ""),
            wraplength=280,
            justify="left",
            font=title_font,
            bg=COLORS["panel"],
            fg=COLORS["muted"] if completed else COLORS["ink"],
            anchor="w",
        ).pack(anchor="w")
        if task["description"]:
            tk.Label(
                text_area,
                text=task["description"][:180].replace("\n", " ")
                + ("…" if len(task["description"]) > 180 else ""),
                font=(FONT, 8),
                bg=COLORS["panel"],
                fg=COLORS["muted"],
                anchor="w",
                justify="left",
                wraplength=280,
            ).pack(anchor="w", pady=(3, 0))

        due_text = "No due date"
        due_color = COLORS["muted"]
        if due:
            due_text = f"Due {due}"
            if overdue:
                due_text = f"Past due · {due}"
                due_color = COLORS["red"]
            else:
                due_color = COLORS["ink"]
        tk.Label(
            text_area,
            text=due_text,
            font=(FONT, 8, "bold" if overdue else "normal"),
            bg=COLORS["panel"],
            fg=due_color,
            anchor="w",
        ).pack(anchor="w", pady=(7, 0))

        badge_bg, badge_fg = self._priority_colors(task["priority"])
        tk.Label(
            body,
            text=task["priority"].upper(),
            font=(FONT, 7, "bold"),
            bg=badge_bg,
            fg=badge_fg,
            padx=9,
            pady=5,
        ).grid(row=0, column=2, rowspan=2, padx=(12, 12), sticky="n")
        action_area = tk.Frame(body, bg=COLORS["panel"])
        action_area.grid(row=0, column=3, rowspan=2, sticky="n")
        tk.Button(
            action_area,
            text="Edit",
            command=lambda item=task: self._open_editor(item),
            font=(FONT, 8, "bold"),
            bd=0,
            padx=9,
            pady=4,
            bg=COLORS["panel"],
            fg=COLORS["accent"],
            activebackground=COLORS["soft_blue"],
        ).pack(side="left", padx=(0, 4))
        tk.Button(
            action_area,
            text="Delete",
            command=lambda item=task: self._delete(item),
            font=(FONT, 8),
            bd=0,
            padx=8,
            pady=4,
            bg=COLORS["panel"],
            fg=COLORS["muted"],
            activebackground=COLORS["red_bg"],
            activeforeground=COLORS["red"],
        ).pack(side="left")

    def _refresh(self) -> None:
        try:
            all_tasks = self.repo.list_tasks()
            priority = self.priority_filter_var.get()
            self.visible_tasks = self.repo.list_tasks(
                search=self.search_var.get(),
                status=self.status_var.get(),
                priority=priority if priority in PRIORITIES else "All",
            )
        except sqlite3.Error as exc:
            messagebox.showerror("Could not load tasks", str(exc), parent=self.root)
            return

        self.today = date.today()
        self.today_text.set(self.today.strftime("%A, %B %d"))
        today = self.today.isoformat()
        active = sum(not bool(task["is_completed"]) for task in all_tasks)
        completed = len(all_tasks) - active
        overdue = sum(
            1
            for task in all_tasks
            if not task["is_completed"] and task["due_date"] and task["due_date"] < today
        )
        self.stat_values["active"].configure(text=str(active))
        self.stat_values["completed"].configure(text=str(completed))
        self.stat_values["overdue"].configure(text=str(overdue))
        heading = {"All": "All tasks", "Active": "Active tasks", "Completed": "Completed tasks"}.get(
            self.status_var.get(), "All tasks"
        )
        self.list_heading.configure(text=heading)
        count_word = "task" if len(self.visible_tasks) == 1 else "tasks"
        self.result_count.configure(text=f"{len(self.visible_tasks)} {count_word}")
        for widget in self.cards_frame.winfo_children():
            widget.destroy()
        if self.visible_tasks:
            for task in self.visible_tasks:
                self._task_card(task)
        else:
            self._empty_state()
        self.cards_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.canvas.yview_moveto(0)
        self._update_nav()

    def _empty_state(self) -> None:
        box = tk.Frame(
            self.cards_frame,
            bg=COLORS["panel"],
            highlightthickness=1,
            highlightbackground=COLORS["line"],
        )
        box.pack(fill="x", pady=(0, 8))
        tk.Label(
            box,
            text="✓",
            font=(FONT, 18, "bold"),
            bg=COLORS["green_bg"],
            fg=COLORS["green"],
            width=3,
            height=1,
        ).pack(pady=(18, 8))
        tk.Label(
            box, text="No tasks to show", font=(FONT, 12, "bold"), bg=COLORS["panel"], fg=COLORS["ink"]
        ).pack()
        tk.Label(
            box,
            text="Add a task above or adjust your filters to see more.",
            font=(FONT, 9),
            bg=COLORS["panel"],
            fg=COLORS["muted"],
        ).pack(pady=(4, 18))

    def _toggle(self, task: dict) -> None:
        try:
            self.repo.set_completed(task["id"], not bool(task["is_completed"]))
        except sqlite3.Error as exc:
            messagebox.showerror("Could not update task", str(exc), parent=self.root)
            return
        self._refresh()

    def _delete(self, task: dict) -> None:
        if not messagebox.askyesno("Delete task", f"Delete ‘{task['title']}’?", parent=self.root):
            return
        try:
            self.repo.delete(task["id"])
        except sqlite3.Error as exc:
            messagebox.showerror("Could not delete task", str(exc), parent=self.root)
            return
        self._refresh()

    def _export_csv(self) -> None:
        if not self.visible_tasks:
            messagebox.showinfo(
                "Nothing to export", "There are no tasks in the current view.", parent=self.root
            )
            return
        target = filedialog.asksaveasfilename(
            parent=self.root,
            title="Export visible tasks",
            defaultextension=".csv",
            initialfile="tasks.csv",
            filetypes=(("CSV files", "*.csv"),),
        )
        if not target:
            return
        try:
            path = Path(target)
            if path.suffix.lower() != ".csv" or (
                path.exists() and path.samefile(self.repo.database_path)
            ):
                messagebox.showerror("Export failed", "Choose a separate .csv file.", parent=self.root)
                return
            with path.open("w", newline="", encoding="utf-8-sig") as handle:
                fields = ("id", "title", "description", "due_date", "priority", "status", "created_at")
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                for task in self.visible_tasks:
                    writer.writerow(
                        {
                            "id": task["id"],
                            "title": task["title"],
                            "description": task["description"],
                            "due_date": task["due_date"] or "",
                            "priority": task["priority"],
                            "status": "Completed" if task["is_completed"] else "Active",
                            "created_at": task["created_at"],
                        }
                    )
        except OSError as exc:
            messagebox.showerror("Export failed", str(exc), parent=self.root)
            return
        messagebox.showinfo(
            "Export complete", f"Exported {len(self.visible_tasks)} tasks.", parent=self.root
        )

    def _on_mousewheel(self, event) -> None:
        if (
            event.widget.winfo_toplevel() == self.root
            and self.canvas.bbox("all")[3] > self.canvas.winfo_height()
        ):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


def main() -> None:
    root = tk.Tk()
    try:
        TodoListApp(root)
    except (OSError, sqlite3.Error) as exc:
        messagebox.showerror(
            "Cannot open task database",
            f"Check the project folder and data/tasks.db.\n{exc}",
            parent=root,
        )
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
