import os

import psycopg2
import pymysql
from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_cors import CORS
from pymongo import MongoClient

from routes.task_routes import task_bp

load_dotenv(override=True)


def create_app():
    app = Flask(__name__)
    CORS(app)

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "success", "message": "TriDB Task Engine is running"})

    @app.route("/api/health/databases", methods=["GET"])
    def health_databases():
        result = {
            "postgres": _check_postgres(),
            "maria": _check_maria(),
            "mongo": _check_mongo(),
        }
        overall_ok = all(item["ok"] for item in result.values())
        return (
            jsonify(
                {
                    "status": "success" if overall_ok else "error",
                    "message": "all databases connected" if overall_ok else "some databases unavailable",
                    "data": result,
                }
            ),
            200 if overall_ok else 503,
        )

    app.register_blueprint(task_bp, url_prefix="/api")
    return app


def _check_postgres():
    conn = None
    try:
        conn = psycopg2.connect(
            dbname=os.getenv("POSTGRES_DB", "multi_db_task"),
            user=os.getenv("POSTGRES_USER", "postgres"),
            password=os.getenv("POSTGRES_PASSWORD", "postgres"),
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=os.getenv("POSTGRES_PORT", "5432"),
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
            cur.fetchone()
        return {"ok": True, "error": None}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
    finally:
        if conn:
            conn.close()


def _check_maria():
    conn = None
    try:
        conn = pymysql.connect(
            host=os.getenv("MARIA_HOST", "localhost"),
            user=os.getenv("MARIA_USER", "root"),
            password=os.getenv("MARIA_PASSWORD", ""),
            database=os.getenv("MARIA_DB", "multi_db_task"),
            port=int(os.getenv("MARIA_PORT", "3306")),
            connect_timeout=3,
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
            cur.fetchone()
        return {"ok": True, "error": None}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
    finally:
        if conn:
            conn.close()


def _check_mongo():
    client = None
    try:
        client = MongoClient(
            os.getenv("MONGO_URI", "mongodb://localhost:27017/"),
            serverSelectionTimeoutMS=3000,
        )
        client.admin.command("ping")
        return {"ok": True, "error": None}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
    finally:
        if client:
            client.close()


if __name__ == "__main__":
    flask_app = create_app()
    flask_app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
