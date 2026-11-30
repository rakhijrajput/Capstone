from pymongo import ReturnDocument
from pymongo.collection import Collection
from pymongo.errors import DuplicateKeyError
from pymongo.database import Database

from app.config import settings
from app.db.collections import (
    alert_from_document,
    alert_to_document,
    device_from_document,
    device_to_document,
)
from app.exceptions import DeviceAlreadyExistsError
from app.models import AlertResponse, DeviceCreate, DeviceResponse, DeviceStatus


class MongoDeviceRepository:
    def __init__(self, database: Database) -> None:
        self._devices: Collection = database[settings.devices_collection]
        self._alerts: Collection = database[settings.alerts_collection]

    def add_device(self, device: DeviceCreate) -> DeviceResponse:
        document = device_to_document(device)
        try:
            self._devices.insert_one(document)
        except DuplicateKeyError as exc:
            raise DeviceAlreadyExistsError(device.device_id) from exc
        return device_from_document(document)

    def list_devices(self) -> list[DeviceResponse]:
        documents = self._devices.find({}, {"_id": False})
        return [device_from_document(document) for document in documents]

    def get_device(self, device_id: str) -> DeviceResponse | None:
        document = self._devices.find_one(
            {"device_id": device_id}, {"_id": False}
        )
        if document is None:
            return None
        return device_from_document(document)

    def update_status(
        self, device_id: str, status: DeviceStatus
    ) -> DeviceResponse | None:
        document = self._devices.find_one_and_update(
            {"device_id": device_id},
            {"$set": {"status": status}},
            projection={"_id": False},
            return_document=ReturnDocument.AFTER,
        )
        if document is None:
            return None
        return device_from_document(document)

    def save_alert(self, alert: AlertResponse) -> AlertResponse:
        document = alert_to_document(alert)
        self._alerts.insert_one(document)
        return alert_from_document(document)

    def list_alerts(self) -> list[AlertResponse]:
        documents = self._alerts.find({}, {"_id": False})
        return [alert_from_document(document) for document in documents]