from fastapi import Depends
from sqlalchemy.orm import Session

from app.config import settings
from app.db.session import get_db
from app.repositories.device_repository import InMemoryDeviceRepository
from app.repositories.device_repository_interface import DeviceRepository
from app.repositories.mysql_device_repository import MySqlDeviceRepository


_in_memory_repository = InMemoryDeviceRepository()


def get_device_repository(
    db: Session = Depends(get_db),
) -> DeviceRepository:
    if settings.repository_backend == "mysql":
        return MySqlDeviceRepository(db)
    return _in_memory_repository
