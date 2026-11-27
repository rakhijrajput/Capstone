import pytest

from app.models import DeviceCreate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


@pytest.fixture
def service_and_repository():
    repository = InMemoryDeviceRepository()
    return DeviceService(repository), repository


def make_device(device_id: str = "RTR-101", status: str = "online") -> DeviceCreate:
    return DeviceCreate(
        device_id=device_id,
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
        status=status,
    )


def test_register_device(service_and_repository):
    service, _ = service_and_repository

    registered = service.register(make_device())

    assert registered.device_id == "RTR-101"
    assert registered.status == "online"


def test_duplicate_device_id_raises_error(service_and_repository):
    service, _ = service_and_repository
    service.register(make_device())

    with pytest.raises(DeviceAlreadyExistsError):
        service.register(make_device())


def test_missing_device_raises_error(service_and_repository):
    service, _ = service_and_repository

    with pytest.raises(DeviceNotFoundError):
        service.get("MISSING")


def test_initial_offline_registration_does_not_create_alert(service_and_repository):
    service, _ = service_and_repository

    service.register(make_device(status="offline"))

    assert service.list_alerts() == []


def test_online_to_offline_creates_one_alert(service_and_repository):
    service, _ = service_and_repository
    service.register(make_device())

    updated = service.update_status("RTR-101", "offline")

    assert updated.status == "offline"
    assert len(service.list_alerts()) == 1
    assert service.list_alerts()[0].device_id == "RTR-101"
    assert service.list_alerts()[0].timestamp.tzinfo is not None


def test_repeated_offline_update_does_not_create_another_alert(service_and_repository):
    service, _ = service_and_repository
    service.register(make_device())
    service.update_status("RTR-101", "offline")

    service.update_status("RTR-101", "offline")

    assert len(service.list_alerts()) == 1