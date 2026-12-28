# To-Do List Manager

A desktop task management application built with Python, Tkinter, and SQLite as part of the SE2 · IT – Advanced Programming Tools course.

**Team:** Sandy Hany, Heba Hesham, Belal Hossam, Adam Eslam

## Overview

To-Do List Manager is designed to keep daily tasks organized in one local workspace without relying on external servers or complex setups. Every task can hold a title, description, priority level, due date, and completion status, all stored automatically in a local SQLite database.

## Key Features

- **Task management:** Add tasks quickly, edit full details (title, description, deadline, priority), mark items as completed or reopen them, and delete tasks with confirmation.
- **Smart organization:** Automatic list ordering prioritizes open tasks first, then High priority items, followed by the nearest due date.
- **Search and filtering:** Search across both task titles and descriptions, and filter the view by status (All / Completed) and priority level.
- **Local storage:** Tasks persist automatically inside `data/tasks.db` between sessions.
- **CSV export:** Export only the currently visible/filtered tasks to a CSV file for reporting or sharing.

## Tech Stack

- **Language:** Python 3.10+
- **GUI:** Tkinter
- **Database:** SQLite3 (built into Python)
- **Dependencies:** Standard library only (no external pip packages required)

## Project Structure

- `main.py` — Application entry point
- `app.py` — Tkinter user interface, task operations, search, filtering, and CSV export
- `database.py` — SQLite connection, schema creation, and CRUD queries
- `requirements.txt` — Environment notes (standard library only)
- `.gitignore` — Excludes local runtime files such as `data/` and `__pycache__/`
