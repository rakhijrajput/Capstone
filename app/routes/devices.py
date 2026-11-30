from collections.abc import Callable

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_device_repository
from app.models import AlertResponse, DeviceCreate, DeviceResponse, StatusUpdate
from app.repositories.device_repository_interface import DeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


def create_device_router(
    repository_dependency: Callable[..., DeviceRepository] = get_device_repository,
) -> APIRouter:
    router = APIRouter()

    @router.post(
        "/devices",
        response_model=DeviceResponse,
        status_code=status.HTTP_201_CREATED,
        responses={409: {"description": "A device with this ID already exists"}},
    )
    def register_device(
        device: DeviceCreate,
        repository: DeviceRepository = Depends(repository_dependency),
    ) -> DeviceResponse:
        service = DeviceService(repository)
        try:
            return service.register(device)
        except DeviceAlreadyExistsError as exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Device '{exc}' already exists",
            ) from exc

    @router.get("/devices", response_model=list[DeviceResponse])
    def list_devices(
        repository: DeviceRepository = Depends(repository_dependency),
    ) -> list[DeviceResponse]:
        service = DeviceService(repository)
        return service.list()

    @router.get(
        "/devices/{device_id}",
        response_model=DeviceResponse,
        responses={404: {"description": "Device not found"}},
    )
    def get_device(
        device_id: str,
        repository: DeviceRepository = Depends(repository_dependency),
    ) -> DeviceResponse:
        service = DeviceService(repository)
        try:
            return service.get(device_id)
        except DeviceNotFoundError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Device '{device_id}' not found",
            ) from exc

    @router.patch(
        "/devices/{device_id}/status",
        response_model=DeviceResponse,
        responses={404: {"description": "Device not found"}},
    )
    def update_device_status(
        device_id: str,
        update: StatusUpdate,
        repository: DeviceRepository = Depends(repository_dependency),
    ) -> DeviceResponse:
        service = DeviceService(repository)
        try:
            return service.update_status(device_id, update.status)
        except DeviceNotFoundError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Device '{device_id}' not found",
            ) from exc

    @router.get("/alerts", response_model=list[AlertResponse])
    def list_alerts(
        repository: DeviceRepository = Depends(repository_dependency),
    ) -> list[AlertResponse]:
        service = DeviceService(repository)
        return service.list_alerts()

    return router
