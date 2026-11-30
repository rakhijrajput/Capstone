from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from app.config import settings
from app.exceptions import DeviceAlreadyExistsError
from app.models import AlertResponse, DeviceCreate
from app.repositories.mongo_device_repository import MongoDeviceRepository


def make_repository() -> tuple[
    MongoDeviceRepository, MagicMock, MagicMock
]:
    devices = MagicMock()
    alerts = MagicMock()
    database = {
        settings.devices_collection: devices,
        settings.alerts_collection: alerts,
    }
    return MongoDeviceRepository(database), devices, alerts


def make_device() -> DeviceCreate:
    return DeviceCreate(
        device_id="RTR-101",
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
    )


def test_add_device_returns_domain_model_without_mongo_id() -> None:
    repository, devices, _ = make_repository()
    devices.insert_one.side_effect = lambda document: document.update(
        {"_id": object()}
    )

    result = repository.add_device(make_device())

    inserted = devices.insert_one.call_args.args[0]
    assert inserted["device_id"] == "RTR-101"
    assert result.device_id == "RTR-101"
    assert "_id" not in result.model_dump()


def test_duplicate_device_id_becomes_service_error() -> None:
    repository, devices, _ = make_repository()
    devices.insert_one.side_effect = DuplicateKeyError("duplicate key")

    with pytest.raises(DeviceAlreadyExistsError, match="RTR-101"):
        repository.add_device(make_device())


def test_list_and_get_devices_strip_mongo_id() -> None:
    repository, devices, _ = make_repository()
    document = {
        "_id": object(),
        "device_id": "RTR-101",
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": "online",
    }
    devices.find.return_value = [document]
    devices.find_one.return_value = document

    listed = repository.list_devices()
    fetched = repository.get_device("RTR-101")

    assert listed[0].device_id == "RTR-101"
    assert fetched is not None
    assert fetched.device_id == "RTR-101"
    assert "_id" not in listed[0].model_dump()
    assert "_id" not in fetched.model_dump()


def test_update_status_returns_updated_device_without_mongo_id() -> None:
    repository, devices, _ = make_repository()
    devices.find_one_and_update.return_value = {
        "_id": object(),
        "device_id": "RTR-101",
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": "offline",
    }

    updated = repository.update_status("RTR-101", "offline")

    assert updated is not None
    assert updated.status == "offline"
    assert "_id" not in updated.model_dump()
    assert devices.find_one_and_update.call_args.kwargs["return_document"] == (
        ReturnDocument.AFTER
    )


def test_save_and_list_alerts_strip_mongo_id() -> None:
    repository, _, alerts = make_repository()
    alert = AlertResponse(
        device_id="RTR-101",
        message="Device changed from online to offline.",
        timestamp=datetime.now(timezone.utc),
    )
    alerts.insert_one.side_effect = lambda document: document.update(
        {"_id": object()}
    )
    alerts.find.return_value = [
        {
            "_id": object(),
            "device_id": alert.device_id,
            "message": alert.message,
            "timestamp": alert.timestamp,
        }
    ]

    saved = repository.save_alert(alert)
    listed = repository.list_alerts()

    assert saved == alert
    assert listed == [alert]
    assert "_id" not in saved.model_dump()
    assert "_id" not in listed[0].model_dump()