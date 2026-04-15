import os
from datetime import datetime

import psycopg2
from psycopg2.extras import RealDictCursor

from repositories.base_repo import TaskRepository


class PostgresRepository(TaskRepository):
    def __init__(self):
        self.conn = psycopg2.connect(
            dbname=os.getenv("POSTGRES_DB", "multi_db_task"),
            user=os.getenv("POSTGRES_USER", "postgres"),
            password=os.getenv("POSTGRES_PASSWORD", "postgres"),
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=os.getenv("POSTGRES_PORT", "5432"),
        )
        self._ensure_table()

    def _ensure_table(self):
        with self.conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
        self.conn.commit()

    @staticmethod
    def _normalize(task):
        if not task:
            return None
        return {
            "id": str(task["id"]),
            "title": task["title"],
            "description": task.get("description", ""),
            "status": task.get("status", "pending"),
            "created_at": task["created_at"].isoformat()
            if isinstance(task.get("created_at"), datetime)
            else task.get("created_at"),
        }

    def get_all(self):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM tasks ORDER BY id DESC;")
            rows = cur.fetchall()
        return [self._normalize(row) for row in rows]

    def get_one(self, task_id):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM tasks WHERE id = %s;", (int(task_id),))
            row = cur.fetchone()
        return self._normalize(row)

    def create(self, data):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                INSERT INTO tasks (title, description, status)
                VALUES (%s, %s, %s)
                RETURNING *;
                """,
                (
                    data["title"],
                    data.get("description", ""),
                    data.get("status", "pending"),
                ),
            )
            row = cur.fetchone()
        self.conn.commit()
        return self._normalize(row)

    def update(self, task_id, data):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                UPDATE tasks
                SET title = %s,
                    description = %s,
                    status = %s
                WHERE id = %s
                RETURNING *;
                """,
                (
                    data["title"],
                    data.get("description", ""),
                    data.get("status", "pending"),
                    int(task_id),
                ),
            )
            row = cur.fetchone()
        self.conn.commit()
        return self._normalize(row)

    def delete(self, task_id):
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM tasks WHERE id = %s;", (int(task_id),))
            deleted = cur.rowcount > 0
        self.conn.commit()
        return deleted
