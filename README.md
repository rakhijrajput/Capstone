# NetPulse

A small FastAPI modular monolith with route, service, repository, and event
modules. MongoDB is the default repository; set `NETPULSE_REPOSITORY=memory`
to use process-local device and alert storage that resets when the server
restarts.

## Run

```bash
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Run the tests with `python -m pytest -q`.

Configure the MongoDB URI, database, and collection names in `.env` (copy
`.env.example`) when using the default MongoDB repository.

FastAPI builds `/openapi.json` from the registered routes and their Pydantic
request/response models; Swagger UI at `/docs` uses that schema.

## MongoDB indexes

With MongoDB running and `.env` configured from `.env.example`, create and
verify the collections and indexes before starting the API:

```bash
./.venv/bin/python -m app.db.setup_indexes
uvicorn app.main:app --reload
```

The setup command prints the selected database, collections, and index names.
For the default settings, verify directly with `mongosh`:

```bash
mongosh "mongodb://localhost:27017/netpulse" --eval 'db.getCollectionNames(); db.devices.getIndexes(); db.alerts.getIndexes()'
```

Confirm `devices` has the unique `uq_devices_device_id` index and `alerts`
has the `ix_alerts_device_id_timestamp` compound index.

Device documents may include an optional `location`. Reads of older documents
without that field default it to `null`; no backfill is required.

## Standalone SQLAlchemy lab

The repository also includes a separate async FastAPI + SQLAlchemy example in
`fastapi_sqlalchemy_lab.py`. It does not replace the MongoDB-backed NetPulse
application.

Install the lab dependencies and start it with SQLite (the default):

```bash
python -m pip install -r requirements-sqlalchemy-lab.txt
uvicorn fastapi_sqlalchemy_lab:app --reload
```

The lab creates `netpulse_lab.db` locally and exposes the device endpoints at
`/devices`. To use MySQL instead, set `DATABASE_URL` to an
`mysql+aiomysql://...` connection URL before starting Uvicorn. Run its isolated
integration tests with:

```bash
python -m pytest -q test_fastapi_sqlalchemy.py
```
