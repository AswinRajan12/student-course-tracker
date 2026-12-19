from contextlib import closing
import sqlite3
from typing import Any, Dict, List, Optional


class TaskDatabase:
    """Handles SQLite database connection and CRUD operations for student course tasks."""

    def __init__(self, db_path: str = "tasks.db") -> None:
        self.db_path = db_path
        self._initialize_table()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return closing(conn)

    def _initialize_table(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    course TEXT NOT NULL,
                    due_date TEXT DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'Pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()

    def get_all_tasks(self, status_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            if status_filter in ("Pending", "Completed"):
                rows = conn.execute(
                    "SELECT * FROM tasks WHERE status = ? ORDER BY id DESC",
                    (status_filter,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM tasks ORDER BY id DESC"
                ).fetchall()
            return [dict(row) for row in rows]

    def get_task_by_id(self, task_id: int) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM tasks WHERE id = ?", (task_id,)
            ).fetchone()
            return dict(row) if row else None

    def create_task(self, title: str, course: str, due_date: str = "") -> Dict[str, Any]:
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO tasks (title, course, due_date, status) VALUES (?, ?, ?, 'Pending')",
                (title.strip(), course.strip(), due_date.strip()),
            )
            conn.commit()
            return self.get_task_by_id(cursor.lastrowid)  # type: ignore[arg-type]

    def update_task(
        self,
        task_id: int,
        title: Optional[str] = None,
        course: Optional[str] = None,
        due_date: Optional[str] = None,
        status: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        existing = self.get_task_by_id(task_id)
        if not existing:
            return None

        new_title = title.strip() if title is not None else existing["title"]
        new_course = course.strip() if course is not None else existing["course"]
        new_due = due_date.strip() if due_date is not None else existing["due_date"]
        new_status = status if status in ("Pending", "Completed") else existing["status"]

        with self._connect() as conn:
            conn.execute(
                """
                UPDATE tasks
                SET title = ?, course = ?, due_date = ?, status = ?
                WHERE id = ?
                """,
                (new_title, new_course, new_due, new_status, task_id),
            )
            conn.commit()
        return self.get_task_by_id(task_id)

    def delete_task(self, task_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
            return cursor.rowcount > 0
