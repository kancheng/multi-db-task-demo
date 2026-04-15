import os

from flask import Blueprint, jsonify, request

from config.db_selector import SUPPORTED_DBS, get_repo
from services.task_service import TaskService

task_bp = Blueprint("tasks", __name__)


def _response(data, db, message="ok", status="success", code=200):
    return jsonify({"status": status, "message": message, "db": db, "data": data}), code


def _validate_payload(payload):
    if not payload or not payload.get("title"):
        return False, "title is required"
    status = payload.get("status", "pending")
    if status not in {"pending", "done"}:
        return False, "status must be pending or done"
    return True, None


def _requested_db():
    db_override = request.args.get("db", "").lower() or None
    if db_override and db_override in SUPPORTED_DBS:
        return db_override
    env_db = os.getenv("DB_TYPE", "postgres").lower()
    return env_db if env_db in SUPPORTED_DBS else "postgres"


def _get_service():
    db_override = request.args.get("db", "").lower() or None
    requested_db = _requested_db()
    try:
        repo, db_type = get_repo(db_override)
        return TaskService(repo), db_type, None
    except Exception as exc:  # pragma: no cover - runtime integration safeguard
        return None, requested_db, str(exc)


@task_bp.route("/tasks", methods=["GET"])
def list_tasks():
    service, db_type, conn_error = _get_service()
    if conn_error:
        return _response(None, db_type, f"database connection failed: {conn_error}", "error", 503)
    tasks = service.list_tasks()
    return _response(tasks, db_type)


@task_bp.route("/tasks/<task_id>", methods=["GET"])
def get_task(task_id):
    service, db_type, conn_error = _get_service()
    if conn_error:
        return _response(None, db_type, f"database connection failed: {conn_error}", "error", 503)
    task = service.get_task(task_id)
    if not task:
        return _response(None, db_type, "task not found", "error", 404)
    return _response(task, db_type)


@task_bp.route("/tasks", methods=["POST"])
def create_task():
    payload = request.get_json(silent=True) or {}
    is_valid, error = _validate_payload(payload)
    if not is_valid:
        return _response(None, "n/a", error, "error", 400)
    service, db_type, conn_error = _get_service()
    if conn_error:
        return _response(None, db_type, f"database connection failed: {conn_error}", "error", 503)
    created = service.create_task(payload)
    return _response(created, db_type, "task created", code=201)


@task_bp.route("/tasks/<task_id>", methods=["PUT"])
def update_task(task_id):
    payload = request.get_json(silent=True) or {}
    is_valid, error = _validate_payload(payload)
    if not is_valid:
        return _response(None, "n/a", error, "error", 400)
    service, db_type, conn_error = _get_service()
    if conn_error:
        return _response(None, db_type, f"database connection failed: {conn_error}", "error", 503)
    updated = service.update_task(task_id, payload)
    if not updated:
        return _response(None, db_type, "task not found", "error", 404)
    return _response(updated, db_type, "task updated")


@task_bp.route("/tasks/<task_id>", methods=["DELETE"])
def delete_task(task_id):
    service, db_type, conn_error = _get_service()
    if conn_error:
        return _response(None, db_type, f"database connection failed: {conn_error}", "error", 503)
    deleted = service.delete_task(task_id)
    if not deleted:
        return _response(None, db_type, "task not found", "error", 404)
    return _response({"deleted": True, "id": task_id}, db_type, "task deleted")
