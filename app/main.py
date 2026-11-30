from fastapi import FastAPI

from app.routes.devices import create_device_router


app = FastAPI(title="NetPulse")
app.include_router(create_device_router())


@app.get("/health", response_model=dict[str, str])
def health() -> dict[str, str]:
    return {"status": "ok"}
