from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

import app.dependencies as dependencies
from app.dependencies import get_device_repository
from app.repositories.device_repository import InMemoryDeviceRepository
from app.repositories.mongo_device_repository import MongoDeviceRepository


def test_dependency_returns_shared_in_memory_repository(
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        dependencies, "settings", SimpleNamespace(repository_backend="memory")
    )

    first = get_device_repository()
    second = get_device_repository()

    assert isinstance(first, InMemoryDeviceRepository)
    assert first is second


def test_dependency_selects_mongodb_repository(monkeypatch) -> None:
    database = MagicMock()
    monkeypatch.setattr(
        dependencies, "settings", SimpleNamespace(repository_backend="mongodb")
    )
    monkeypatch.setattr(dependencies, "get_database", lambda: database)

    repository = get_device_repository()

    assert isinstance(repository, MongoDeviceRepository)


def test_dependency_rejects_unknown_repository_backend(monkeypatch) -> None:
    monkeypatch.setattr(
        dependencies, "settings", SimpleNamespace(repository_backend="other")
    )

    from app.exceptions import InvalidRepositoryBackendError

    with pytest.raises(InvalidRepositoryBackendError):
        get_device_repository()