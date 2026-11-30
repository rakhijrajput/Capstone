from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any, TypedDict

from pymongo import ASCENDING
from pymongo.database import Database

from app.config import settings
from app.models import AlertResponse, DeviceCreate, DeviceResponse


class DeviceDocument(TypedDict):
    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: str
    location: str | None


class AlertDocument(TypedDict):
    device_id: str
    message: str
    timestamp: datetime


def device_to_document(device: DeviceCreate | DeviceResponse) -> DeviceDocument:
    return {
        "device_id": device.device_id,
        "name": device.name,
        "device_type": device.device_type,
        "ip_address": str(device.ip_address),
        "status": device.status,
        "location": device.location,
    }


def device_from_document(document: Mapping[str, Any]) -> DeviceResponse:
    return DeviceResponse(
        device_id=document["device_id"],
        name=document["name"],
        device_type=document["device_type"],
        ip_address=document["ip_address"],
        status=document["status"],
        location=document.get("location"),
    )


def alert_to_document(alert: AlertResponse) -> AlertDocument:
    return {
        "device_id": alert.device_id,
        "message": alert.message,
        "timestamp": _as_utc(alert.timestamp),
    }


def alert_from_document(document: Mapping[str, Any]) -> AlertResponse:
    return AlertResponse(
        device_id=document["device_id"],
        message=document["message"],
        timestamp=_as_utc(document["timestamp"]),
    )


def ensure_indexes(db: Database) -> None:
    db[settings.devices_collection].create_index(
        [("device_id", ASCENDING)],
        unique=True,
        name="uq_devices_device_id",
    )
    db[settings.alerts_collection].create_index(
        [("device_id", ASCENDING), ("timestamp", ASCENDING)],
        name="ix_alerts_device_id_timestamp",
    )


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)