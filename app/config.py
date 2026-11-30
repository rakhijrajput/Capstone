import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    mongodb_uri: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    mongodb_db_name: str = os.getenv("MONGODB_DB_NAME", "netpulse")
    devices_collection: str = os.getenv("DEVICES_COLLECTION", "devices")
    alerts_collection: str = os.getenv("ALERTS_COLLECTION", "alerts")
    repository_backend: str = os.getenv("NETPULSE_REPOSITORY", "mongodb").lower()


settings = Settings()