# NetPulse

A small FastAPI modular monolith for network-device monitoring exercises.
The application is organized into route, service, repository, and event
modules. Its baseline repository is in-memory; MySQL session configuration is
available for the MySQL persistence steps.

## Run

From the project root, activate your virtual environment, install dependencies,
and start the development server:

```bash
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000/docs> for the interactive API documentation.

## Database configuration (later persistence steps)

Copy `.env.example` to `.env` and set the MySQL host, port, database, user, and
password for your local environment. `DATABASE_URL` can be set directly; when
omitted, the URL is assembled from the individual MySQL settings. Set
`NETPULSE_REPOSITORY=mysql` to use the MySQL repository; its default is
`memory`, which keeps local service tests isolated and requires no database.
Never commit the `.env` file. The SQLAlchemy engine and request-scoped session
dependency are defined in `app/db/session.py`.

## Alembic migrations

Create the configured MySQL database before applying migrations. Migrations
`0001_initial` and `0002_add_device_location` are included. From the project
root with `.venv` active, apply all migrations, inspect the current revision,
then verify the second migration can be reversed and reapplied:

```bash
alembic upgrade head
alembic current
alembic downgrade -1
alembic upgrade head
```

Alembic loads `Base.metadata` from `app/db/models.py` and the connection URL
from environment-backed settings in `app/config.py`. To generate a migration
for a future model change, update the ORM model and run:

```bash
alembic revision --autogenerate -m "describe schema change"
```

Review the generated migration before applying it with `alembic upgrade head`.
Do not run the generation command for `location` again; its migration is
already included.

FastAPI generates `/openapi.json` from the registered routes and their request
and response models. Swagger UI at `/docs` displays that schema, including the
model examples and documented HTTP responses.

## Tests and repository replacement

Run the isolated service tests from the project root:

```bash
python -m pytest -q
```

Each test creates its own in-memory repository and service, providing an
isolated repository fixture without requiring a database. Tests cover duplicate
IDs, missing devices, and exactly one alert for an online-to-offline transition.
A later
database-backed repository can implement the same operations
(`add_device`, `list_devices`, `get_device`, `update_status`, `save_alert`, and
`list_alerts`) and be passed into `DeviceService`. That keeps storage changes
out of the service's business rules and the HTTP routes.

## Verify offline-transition alerts

For a clean walkthrough, restart the server first; in-memory devices and
alerts are cleared when the process restarts. In Swagger at `/docs`:

1. Use `POST /devices` to register a device with `device_id` `RTR-101`,
   `name` `Branch Router`, `device_type` `router`, `ip_address` `192.168.10.1`,
   and `status` `online`. Expect HTTP 201.
2. Use `PATCH /devices/RTR-101/status` with `{"status":"offline"}`. Expect
   HTTP 200 and an offline device response.
3. Repeat the same PATCH, then call `GET /alerts`. There should be exactly one
   alert for `RTR-101`; the repeated update does not create another alert.
4. Posting the same device ID again returns HTTP 409.
