from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, Mock

from app.config import settings
from app.db.collections import (
    alert_from_document,
    alert_to_document,
    device_from_document,
    device_to_document,
    ensure_indexes,
)
import app.db.setup_indexes as setup_indexes
from app.models import AlertResponse, DeviceCreate


class FakeCollection:
    def __init__(self) -> None:
        self.created_indexes: list[tuple[object, dict[str, object]]] = []

    def create_index(self, keys: object, **options: object) -> None:
        self.created_indexes.append((keys, options))


class FakeDatabase:
    def __init__(self) -> None:
        self.collections: dict[str, FakeCollection] = {}

    def __getitem__(self, collection_name: str) -> FakeCollection:
        return self.collections.setdefault(collection_name, FakeCollection())


def test_device_document_round_trip() -> None:
    device = DeviceCreate(
        device_id="RTR-101",
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
    )

    document = device_to_document(device)
    restored = device_from_document(document)

    assert document["ip_address"] == "192.168.10.1"
    assert restored.model_dump() == device.model_dump()


def test_device_document_round_trip_preserves_location() -> None:
    device = DeviceCreate(
        device_id="RTR-101",
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
        location="Building A, Floor 2",
    )

    document = device_to_document(device)
    restored = device_from_document(document)

    assert document["location"] == "Building A, Floor 2"
    assert restored.location == "Building A, Floor 2"


def test_legacy_device_document_without_location_defaults_to_none() -> None:
    document = {
        "device_id": "RTR-101",
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": "online",
    }

    restored = device_from_document(document)

    assert restored.location is None


def test_alert_document_round_trip_normalizes_timestamp_to_utc() -> None:
    alert = AlertResponse(
        device_id="RTR-101",
        message="Device changed from online to offline.",
        timestamp=datetime(2026, 1, 1, 14, tzinfo=timezone(timedelta(hours=2))),
    )

    document = alert_to_document(alert)
    restored = alert_from_document(document)

    assert document["timestamp"].hour == 12
    assert document["timestamp"].utcoffset() == timedelta(0)
    assert restored.timestamp == document["timestamp"]


def test_ensure_indexes_creates_unique_device_and_alert_lookup_indexes() -> None:
    database = FakeDatabase()

    ensure_indexes(database)

    devices_indexes = database.collections["devices"].created_indexes
    alerts_indexes = database.collections["alerts"].created_indexes
    assert devices_indexes == [
        (
            [("device_id", 1)],
            {"unique": True, "name": "uq_devices_device_id"},
        )
    ]
    assert alerts_indexes == [
        (
            [("device_id", 1), ("timestamp", 1)],
            {"name": "ix_alerts_device_id_timestamp"},
        )
    ]


def test_setup_indexes_initializes_and_closes_client(
    monkeypatch, capsys
) -> None:
    database = MagicMock()
    database.name = settings.mongodb_db_name
    database.__getitem__.return_value.list_indexes.return_value = [
        {"name": "_id_"}
    ]
    initialize_indexes = Mock()
    close_client = Mock()
    monkeypatch.setattr(setup_indexes, "get_database", lambda: database)
    monkeypatch.setattr(setup_indexes, "ensure_indexes", initialize_indexes)
    monkeypatch.setattr(setup_indexes, "close_mongo_client", close_client)

    setup_indexes.main()

    initialize_indexes.assert_called_once_with(database)
    close_client.assert_called_once_with()
    output = capsys.readouterr().out
    assert f"Database: {settings.mongodb_db_name}" in output
    assert f"{settings.devices_collection} indexes: _id_" in output
    assert f"{settings.alerts_collection} indexes: _id_" in output