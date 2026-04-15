class TaskService:
    def __init__(self, repo):
        self.repo = repo

    def list_tasks(self):
        return self.repo.get_all()

    def get_task(self, task_id):
        return self.repo.get_one(task_id)

    def create_task(self, payload):
        return self.repo.create(payload)

    def update_task(self, task_id, payload):
        return self.repo.update(task_id, payload)

    def delete_task(self, task_id):
        return self.repo.delete(task_id)
