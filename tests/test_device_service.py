from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.models import AlertResponse, DeviceCreate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


@pytest.fixture
def repository() -> InMemoryDeviceRepository:
    return InMemoryDeviceRepository()


@pytest.fixture
def service(repository: InMemoryDeviceRepository) -> DeviceService:
    return DeviceService(repository)


def make_device(
    device_id: str = "RTR-101",
    status: str = "online",
    ip_address: str = "192.168.10.1",
    location: str | None = None,
) -> DeviceCreate:
    return DeviceCreate(
        device_id=device_id,
        name="Branch Router",
        device_type="router",
        ip_address=ip_address,
        status=status,
        location=location,
    )


def test_registration(service: DeviceService) -> None:
    device = service.register(make_device())

    assert device.device_id == "RTR-101"
    assert device.name == "Branch Router"
    assert device.device_type == "router"
    assert str(device.ip_address) == "192.168.10.1"
    assert device.status == "online"
    assert service.list() == [device]


def test_optional_location_is_preserved_in_memory(service: DeviceService) -> None:
    device = service.register(make_device(location="Building A, Floor 2"))

    assert device.location == "Building A, Floor 2"


def test_duplicate_registration_raises_error(service: DeviceService) -> None:
    service.register(make_device())

    with pytest.raises(DeviceAlreadyExistsError):
        service.register(make_device())


def test_missing_device_raises_error(service: DeviceService) -> None:
    with pytest.raises(DeviceNotFoundError):
        service.get("missing")

    with pytest.raises(DeviceNotFoundError):
        service.update_status("missing", "offline")


def test_initial_offline_registration_does_not_create_alert(
    service: DeviceService,
) -> None:
    service.register(make_device(device_id="RTR-OFF", status="offline"))

    assert service.list_alerts() == []


def test_online_to_offline_creates_one_alert(service: DeviceService) -> None:
    service.register(make_device())
    updated = service.update_status("RTR-101", "offline")
    alerts = service.list_alerts()

    assert updated.status == "offline"
    assert len(alerts) == 1
    assert alerts[0].device_id == "RTR-101"
    assert alerts[0].message == "Device RTR-101 changed from online to offline."
    assert alerts[0].timestamp.utcoffset().total_seconds() == 0


def test_repeated_offline_update_does_not_create_another_alert(
    service: DeviceService,
) -> None:
    service.register(make_device())
    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "offline")

    assert len(service.list_alerts()) == 1


def test_repository_device_results_are_copies(
    repository: InMemoryDeviceRepository,
) -> None:
    added = repository.add_device(make_device())

    fetched = repository.get_device("RTR-101")
    listed = repository.list_devices()
    assert fetched is not None
    added.name = "Changed added copy"
    fetched.name = "Changed fetched copy"
    listed[0].name = "Changed listed copy"

    assert repository.get_device("RTR-101").name == "Branch Router"


def test_repository_alert_results_are_copies(
    repository: InMemoryDeviceRepository,
) -> None:
    alert = AlertResponse(
        device_id="RTR-101",
        message="Device changed status.",
        timestamp=datetime.now(timezone.utc),
    )
    added = repository.save_alert(alert)
    added.message = "Changed added copy"
    alert.message = "Changed original"

    saved = repository.list_alerts()[0]
    saved.message = "Changed returned copy"

    assert repository.list_alerts()[0].message == "Device changed status."


def test_repository_storage_is_instance_scoped(
    repository: InMemoryDeviceRepository,
) -> None:
    first = repository
    second = InMemoryDeviceRepository()

    first.add_device(make_device())

    assert len(first.list_devices()) == 1
    assert second.list_devices() == []
    assert second.list_alerts() == []


def test_device_status_defaults_to_online() -> None:
    device = DeviceCreate(
        device_id="RTR-101",
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
    )

    assert device.status == "online"


def test_invalid_ipv4_address_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_device(ip_address="999.168.10.1")
