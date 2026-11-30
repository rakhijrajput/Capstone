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