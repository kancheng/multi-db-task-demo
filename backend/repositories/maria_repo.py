import os
from datetime import datetime

import pymysql
from pymysql.cursors import DictCursor

from repositories.base_repo import TaskRepository


class MariaRepository(TaskRepository):
    def __init__(self):
        self.conn = pymysql.connect(
            host=os.getenv("MARIA_HOST", "localhost"),
            user=os.getenv("MARIA_USER", "root"),
            password=os.getenv("MARIA_PASSWORD", ""),
            database=os.getenv("MARIA_DB", "multi_db_task"),
            port=int(os.getenv("MARIA_PORT", "3306")),
            cursorclass=DictCursor,
            autocommit=False,
        )
        self._ensure_table()

    def _ensure_table(self):
        with self.conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT,
                    status VARCHAR(20) NOT NULL DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                """
            )
        self.conn.commit()

    @staticmethod
    def _normalize(task):
        if not task:
            return None
        created = task.get("created_at")
        return {
            "id": str(task["id"]),
            "title": task["title"],
            "description": task.get("description") or "",
            "status": task.get("status", "pending"),
            "created_at": created.isoformat() if isinstance(created, datetime) else created,
        }

    def get_all(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT * FROM tasks ORDER BY id DESC;")
            rows = cur.fetchall()
        return [self._normalize(row) for row in rows]

    def get_one(self, task_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT * FROM tasks WHERE id = %s;", (int(task_id),))
            row = cur.fetchone()
        return self._normalize(row)

    def create(self, data):
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO tasks (title, description, status)
                VALUES (%s, %s, %s);
                """,
                (
                    data["title"],
                    data.get("description", ""),
                    data.get("status", "pending"),
                ),
            )
            task_id = cur.lastrowid
            cur.execute("SELECT * FROM tasks WHERE id = %s;", (task_id,))
            row = cur.fetchone()
        self.conn.commit()
        return self._normalize(row)

    def update(self, task_id, data):
        with self.conn.cursor() as cur:
            cur.execute(
                """
                UPDATE tasks
                SET title = %s,
                    description = %s,
                    status = %s
                WHERE id = %s;
                """,
                (
                    data["title"],
                    data.get("description", ""),
                    data.get("status", "pending"),
                    int(task_id),
                ),
            )
            if cur.rowcount == 0:
                self.conn.commit()
                return None
            cur.execute("SELECT * FROM tasks WHERE id = %s;", (int(task_id),))
            row = cur.fetchone()
        self.conn.commit()
        return self._normalize(row)

    def delete(self, task_id):
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM tasks WHERE id = %s;", (int(task_id),))
            deleted = cur.rowcount > 0
        self.conn.commit()
        return deleted
