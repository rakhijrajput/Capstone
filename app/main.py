from fastapi import FastAPI

from app.routes.devices import router

app = FastAPI(title="Capstone Network Monitoring API", version="1.0.0")
app.include_router(router)