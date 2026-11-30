from app.config import settings
from app.db.mongo import get_database
from app.exceptions import InvalidRepositoryBackendError
from app.repositories.device_repository import InMemoryDeviceRepository
from app.repositories.device_repository_interface import DeviceRepository
from app.repositories.mongo_device_repository import MongoDeviceRepository


_in_memory_repository = InMemoryDeviceRepository()


def get_device_repository() -> DeviceRepository:
    if settings.repository_backend == "memory":
        return _in_memory_repository
    if settings.repository_backend == "mongodb":
        return MongoDeviceRepository(get_database())
    raise InvalidRepositoryBackendError(settings.repository_backend)
