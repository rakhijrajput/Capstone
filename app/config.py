import os
from dataclasses import dataclass

from dotenv import load_dotenv
from sqlalchemy.engine import URL


load_dotenv()


@dataclass(frozen=True)
class Settings:
    mysql_host: str
    mysql_port: int
    mysql_db: str
    mysql_user: str
    mysql_password: str
    database_url: str
    repository_backend: str


def load_settings() -> Settings:
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    database = os.getenv("MYSQL_DB", "netpulse_db")
    user = os.getenv("MYSQL_USER", "netpulse_user")
    password = os.getenv("MYSQL_PASSWORD", "change_me")
    repository_backend = os.getenv("NETPULSE_REPOSITORY", "memory").lower()
    if repository_backend not in {"memory", "mysql"}:
        raise ValueError("NETPULSE_REPOSITORY must be 'memory' or 'mysql'")
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        database_url = URL.create(
            drivername="mysql+pymysql",
            username=user,
            password=password,
            host=host,
            port=port,
            database=database,
        ).render_as_string(hide_password=False)

    return Settings(
        mysql_host=host,
        mysql_port=port,
        mysql_db=database,
        mysql_user=user,
        mysql_password=password,
        database_url=database_url,
        repository_backend=repository_backend,
    )


settings = load_settings()
