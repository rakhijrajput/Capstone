from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import Device
from app.models import AlertResponse, DeviceCreate
from app.repositories.mysql_device_repository import MySqlDeviceRepository
from app.services.device_service import DeviceAlreadyExistsError


@pytest.fixture
def session() -> MagicMock:
    return MagicMock(spec=Session)


@pytest.fixture
def repository(session: MagicMock) -> MySqlDeviceRepository:
    return MySqlDeviceRepository(session)


def make_device() -> DeviceCreate:
    return DeviceCreate(
        device_id="RTR-101",
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
    )


def test_add_device_commits_and_returns_domain_model(
    repository: MySqlDeviceRepository, session: MagicMock
) -> None:
    result = repository.add_device(make_device())

    session.add.assert_called_once()
    session.commit.assert_called_once()
    session.refresh.assert_called_once()
    assert result.device_id == "RTR-101"
    assert str(result.ip_address) == "192.168.10.1"


def test_duplicate_device_rolls_back_and_translates_error(
    repository: MySqlDeviceRepository, session: MagicMock
) -> None:
    session.commit.side_effect = IntegrityError(
        "INSERT", {}, Exception("duplicate key")
    )

    with pytest.raises(DeviceAlreadyExistsError, match="RTR-101"):
        repository.add_device(make_device())

    session.rollback.assert_called_once()


def test_update_status_commits_and_returns_domain_model(
    repository: MySqlDeviceRepository, session: MagicMock
) -> None:
    record = Device(
        device_id="RTR-101",
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
        status="online",
    )
    session.scalar.return_value = record

    result = repository.update_status("RTR-101", "offline")

    session.commit.assert_called_once()
    session.refresh.assert_called_once_with(record)
    assert result is not None
    assert result.status == "offline"
    assert not isinstance(result, Device)


def test_save_alert_commits_and_returns_domain_model(
    repository: MySqlDeviceRepository, session: MagicMock
) -> None:
    alert = AlertResponse(
        device_id="RTR-101",
        message="Device RTR-101 changed from online to offline.",
        timestamp=datetime.now(timezone.utc),
    )

    result = repository.save_alert(alert)

    session.add.assert_called_once()
    session.commit.assert_called_once()
    session.refresh.assert_called_once()
    assert result == alert
