import sqlite3
from pathlib import Path
from datetime import date

DB_PATH = Path(__file__).resolve().parent / "studymate.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            subject_id INTEGER,
            due_date TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'Medium',
            completed INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(subject_id) REFERENCES subjects(id) ON DELETE SET NULL
        );
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            category TEXT NOT NULL,
            expense_date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT NOT NULL UNIQUE,
            amount REAL NOT NULL CHECK(amount > 0)
        );
        """)
        # Add a few starter subjects only when the subject table is empty.
        count = conn.execute("SELECT COUNT(*) FROM subjects").fetchone()[0]
        if count == 0:
            conn.executemany("INSERT OR IGNORE INTO subjects(name) VALUES (?)",
                             [("Mathematics",), ("Programming",), ("Physics",)])
        conn.commit()

def query_df(sql, params=()):
    import pandas as pd
    with get_connection() as conn:
        return pd.read_sql_query(sql, conn, params=params)

def add_subject(name):
    name = name.strip()
    if not name:
        raise ValueError("Subject name cannot be empty.")
    with get_connection() as conn:
        conn.execute("INSERT INTO subjects(name) VALUES (?)", (name,))
        conn.commit()

def get_subjects():
    return query_df("SELECT id, name FROM subjects ORDER BY name")

def add_task(title, description, subject_id, due_date, priority):
    if not title.strip():
        raise ValueError("Task title cannot be empty.")
    with get_connection() as conn:
        conn.execute("""INSERT INTO tasks(title, description, subject_id, due_date, priority)
                        VALUES (?, ?, ?, ?, ?)""",
                     (title.strip(), description.strip(), subject_id, str(due_date), priority))
        conn.commit()

def update_task(task_id, title, description, subject_id, due_date, priority, completed):
    if not title.strip():
        raise ValueError("Task title cannot be empty.")
    with get_connection() as conn:
        conn.execute("""UPDATE tasks SET title=?, description=?, subject_id=?, due_date=?,
                        priority=?, completed=? WHERE id=?""",
                     (title.strip(), description.strip(), subject_id, str(due_date),
                      priority, int(completed), int(task_id)))
        conn.commit()

def set_task_completed(task_id, completed):
    with get_connection() as conn:
        conn.execute("UPDATE tasks SET completed=? WHERE id=?", (int(completed), int(task_id)))
        conn.commit()

def delete_task(task_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM tasks WHERE id=?", (int(task_id),))
        conn.commit()

def get_tasks():
    return query_df("""SELECT t.id, t.title, t.description, t.subject_id,
                       COALESCE(s.name, 'No subject') AS subject, t.due_date,
                       t.priority, t.completed
                       FROM tasks t LEFT JOIN subjects s ON t.subject_id=s.id
                       ORDER BY t.due_date, t.id DESC""")

def add_expense(description, amount, category, expense_date):
    if not description.strip():
        raise ValueError("Expense description cannot be empty.")
    if float(amount) <= 0:
        raise ValueError("Amount must be greater than zero.")
    with get_connection() as conn:
        conn.execute("""INSERT INTO expenses(description, amount, category, expense_date)
                        VALUES (?, ?, ?, ?)""",
                     (description.strip(), float(amount), category, str(expense_date)))
        conn.commit()

def update_expense(expense_id, description, amount, category, expense_date):
    if not description.strip():
        raise ValueError("Expense description cannot be empty.")
    if float(amount) <= 0:
        raise ValueError("Amount must be greater than zero.")
    with get_connection() as conn:
        conn.execute("""UPDATE expenses SET description=?, amount=?, category=?, expense_date=?
                        WHERE id=?""",
                     (description.strip(), float(amount), category, str(expense_date), int(expense_id)))
        conn.commit()

def delete_expense(expense_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM expenses WHERE id=?", (int(expense_id),))
        conn.commit()

def get_expenses():
    return query_df("SELECT id, description, amount, category, expense_date FROM expenses ORDER BY expense_date DESC, id DESC")

def save_budget(month, amount):
    if float(amount) <= 0:
        raise ValueError("Budget must be greater than zero.")
    with get_connection() as conn:
        conn.execute("""INSERT INTO budgets(month, amount) VALUES (?, ?)
                        ON CONFLICT(month) DO UPDATE SET amount=excluded.amount""",
                     (month, float(amount)))
        conn.commit()

def get_budget(month):
    with get_connection() as conn:
        row = conn.execute("SELECT amount FROM budgets WHERE month=?", (month,)).fetchone()
        return float(row["amount"]) if row else 0.0
