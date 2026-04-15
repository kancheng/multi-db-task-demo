import os
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from pymongo import MongoClient

from repositories.base_repo import TaskRepository


class MongoRepository(TaskRepository):
    def __init__(self):
        client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017/"))
        database = client[os.getenv("MONGO_DB", "multi_db_task")]
        self.collection = database["tasks"]

    @staticmethod
    def _normalize(task):
        if not task:
            return None
        created = task.get("created_at")
        return {
            "id": str(task["_id"]),
            "title": task["title"],
            "description": task.get("description", ""),
            "status": task.get("status", "pending"),
            "created_at": created.isoformat()
            if isinstance(created, datetime)
            else created,
        }

    @staticmethod
    def _to_object_id(task_id):
        try:
            return ObjectId(task_id)
        except (InvalidId, TypeError):
            return None

    def get_all(self):
        tasks = self.collection.find().sort("_id", -1)
        return [self._normalize(task) for task in tasks]

    def get_one(self, task_id):
        object_id = self._to_object_id(task_id)
        if not object_id:
            return None
        task = self.collection.find_one({"_id": object_id})
        return self._normalize(task)

    def create(self, data):
        payload = {
            "title": data["title"],
            "description": data.get("description", ""),
            "status": data.get("status", "pending"),
            "created_at": datetime.now(timezone.utc),
        }
        result = self.collection.insert_one(payload)
        task = self.collection.find_one({"_id": result.inserted_id})
        return self._normalize(task)

    def update(self, task_id, data):
        object_id = self._to_object_id(task_id)
        if not object_id:
            return None
        result = self.collection.update_one(
            {"_id": object_id},
            {
                "$set": {
                    "title": data["title"],
                    "description": data.get("description", ""),
                    "status": data.get("status", "pending"),
                }
            },
        )
        if result.matched_count == 0:
            return None
        task = self.collection.find_one({"_id": object_id})
        return self._normalize(task)

    def delete(self, task_id):
        object_id = self._to_object_id(task_id)
        if not object_id:
            return False
        result = self.collection.delete_one({"_id": object_id})
        return result.deleted_count > 0
