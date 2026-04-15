from abc import ABC, abstractmethod


class TaskRepository(ABC):
    @abstractmethod
    def get_all(self):
        raise NotImplementedError

    @abstractmethod
    def get_one(self, task_id):
        raise NotImplementedError

    @abstractmethod
    def create(self, data):
        raise NotImplementedError

    @abstractmethod
    def update(self, task_id, data):
        raise NotImplementedError

    @abstractmethod
    def delete(self, task_id):
        raise NotImplementedError
