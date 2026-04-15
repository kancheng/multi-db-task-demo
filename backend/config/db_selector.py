import os

from repositories.maria_repo import MariaRepository
from repositories.mongo_repo import MongoRepository
from repositories.postgres_repo import PostgresRepository


SUPPORTED_DBS = {"maria", "postgres", "mongo"}


def _resolve_db_type(db_override=None):
    if db_override and db_override in SUPPORTED_DBS:
        return db_override
    env_db = os.getenv("DB_TYPE", "postgres").lower()
    return env_db if env_db in SUPPORTED_DBS else "postgres"


def get_repo(db_override=None):
    db_type = _resolve_db_type(db_override)
    if db_type == "mongo":
        return MongoRepository(), db_type
    if db_type == "maria":
        return MariaRepository(), db_type
    return PostgresRepository(), db_type
