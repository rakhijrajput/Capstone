from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.mongo import close_mongo_client
from app.routes.devices import create_device_router


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    try:
        yield
    finally:
        close_mongo_client()


app = FastAPI(title="NetPulse", lifespan=lifespan)
app.include_router(create_device_router())


@app.get("/health", response_model=dict[str, str])
def health() -> dict[str, str]:
    return {"status": "ok"}
