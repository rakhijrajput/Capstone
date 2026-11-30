from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import Alert, Device
from app.models import AlertResponse, DeviceCreate, DeviceResponse, DeviceStatus
from app.repositories.device_repository_interface import DeviceRepository
from app.services.device_service import DeviceAlreadyExistsError


class MySqlDeviceRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    @staticmethod
    def _to_device_response(device: Device) -> DeviceResponse:
        return DeviceResponse(
            device_id=device.device_id,
            name=device.name,
            device_type=device.device_type,
            ip_address=device.ip_address,
            status=device.status,
        )

    @staticmethod
    def _to_alert_response(alert: Alert) -> AlertResponse:
        return AlertResponse(
            device_id=alert.device_id,
            message=alert.message,
            timestamp=alert.timestamp,
        )

    def add_device(self, device: DeviceCreate) -> DeviceResponse:
        record = Device(
            device_id=device.device_id,
            name=device.name,
            device_type=device.device_type,
            ip_address=str(device.ip_address),
            status=device.status,
        )
        try:
            self._session.add(record)
            self._session.commit()
            self._session.refresh(record)
        except IntegrityError as exc:
            self._session.rollback()
            raise DeviceAlreadyExistsError(device.device_id) from exc
        except Exception:
            self._session.rollback()
            raise
        return self._to_device_response(record)

    def list_devices(self) -> list[DeviceResponse]:
        devices = self._session.scalars(select(Device).order_by(Device.id)).all()
        return [self._to_device_response(device) for device in devices]

    def get_device(self, device_id: str) -> DeviceResponse | None:
        device = self._session.scalar(
            select(Device).where(Device.device_id == device_id)
        )
        return self._to_device_response(device) if device is not None else None

    def update_status(
        self, device_id: str, status: DeviceStatus
    ) -> DeviceResponse | None:
        device = self._session.scalar(
            select(Device).where(Device.device_id == device_id)
        )
        if device is None:
            return None

        device.status = status
        try:
            self._session.commit()
            self._session.refresh(device)
        except Exception:
            self._session.rollback()
            raise
        return self._to_device_response(device)

    def save_alert(self, alert: AlertResponse) -> AlertResponse:
        record = Alert(
            device_id=alert.device_id,
            message=alert.message,
            timestamp=alert.timestamp,
        )
        try:
            self._session.add(record)
            self._session.commit()
            self._session.refresh(record)
        except Exception:
            self._session.rollback()
            raise
        return self._to_alert_response(record)

    def list_alerts(self) -> list[AlertResponse]:
        alerts = self._session.scalars(
            select(Alert).order_by(Alert.id)
        ).all()
        return [self._to_alert_response(alert) for alert in alerts]
