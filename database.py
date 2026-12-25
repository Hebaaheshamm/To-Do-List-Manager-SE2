"""SQLite repository for task records."""

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

PRIORITIES = ("Low", "Medium", "High")


class TaskRepository:
    def __init__(self, database_path: str | Path | None = None) -> None:
        self.database_path = (
            Path(database_path) if database_path else Path(__file__).parent / "data" / "tasks.db"
        )
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database_path, timeout=1)
        db.row_factory = sqlite3.Row
        return db

    def initialize(self) -> None:
        with closing(self.connect()) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL CHECK(length(trim(title)) > 0),
                description TEXT NOT NULL DEFAULT '',
                due_date TEXT,
                priority TEXT NOT NULL DEFAULT 'Medium' CHECK(priority IN ('Low','Medium','High')),
                is_completed INTEGER NOT NULL DEFAULT 0 CHECK(is_completed IN (0,1)),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            db.execute("CREATE INDEX IF NOT EXISTS idx_tasks_due_date ON tasks(due_date)")
            db.execute("CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(is_completed)")

    def add(self, title: str, description: str, due_date: str | None, priority: str) -> None:
        with closing(self.connect()) as db, db:
            db.execute(
                "INSERT INTO tasks(title,description,due_date,priority) VALUES(?,?,?,?)",
                (title.strip(), description.strip(), due_date, priority),
            )

    def update(
        self, task_id: int, title: str, description: str, due_date: str | None, priority: str
    ) -> None:
        with closing(self.connect()) as db, db:
            db.execute(
                "UPDATE tasks SET title=?,description=?,due_date=?,priority=? WHERE id=?",
                (title.strip(), description.strip(), due_date, priority, task_id),
            )

    def set_completed(self, task_id: int, completed: bool) -> None:
        with closing(self.connect()) as db, db:
            db.execute("UPDATE tasks SET is_completed=? WHERE id=?", (int(completed), task_id))

    def delete(self, task_id: int) -> None:
        with closing(self.connect()) as db, db:
            db.execute("DELETE FROM tasks WHERE id=?", (task_id,))

    def list_tasks(
        self, search: str = "", status: str = "All", priority: str = "All"
    ) -> list[dict[str, Any]]:
        terms: list[str] = []
        args: list[Any] = []
        if search.strip():
            terms.append("(instr(lower(title), lower(?)) OR instr(lower(description), lower(?)))")
            args.extend((search.strip(), search.strip()))
        if status == "Active":
            terms.append("is_completed=0")
        elif status == "Completed":
            terms.append("is_completed=1")
        if priority != "All":
            terms.append("priority=?")
            args.append(priority)
        where = "WHERE " + " AND ".join(terms) if terms else ""
        sql = f"""SELECT id,title,description,due_date,priority,is_completed,created_at FROM tasks {where}
            ORDER BY is_completed, CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END,
            due_date IS NULL, due_date, id DESC"""
        with closing(self.connect()) as db, db:
            rows = db.execute(sql, args).fetchall()
        return [dict(row) for row in rows]
