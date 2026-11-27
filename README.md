# Capstone

A small FastAPI modular monolith for registering devices, updating their status, and recording an alert on an online-to-offline transition. Data is held in memory and resets when the process restarts; this is an architecture exercise, not a production monitoring platform.

## Run

From the project root, create and activate a virtual environment, install dependencies, and start the API:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the six endpoints. To verify the alert behavior, register a device as online, PATCH its status to offline twice, then GET `/alerts`; only one alert is recorded. Re-registering the same device ID returns HTTP 409.

## Architecture

- Routes validate and translate service errors into HTTP responses.
- The service enforces duplicate, missing-device, and status-transition rules without HTTP concerns.
- The repository owns the in-memory dictionaries and lists and returns copies of stored models.
- The event function creates and saves an offline alert through the repository interface.

The service depends on a repository abstraction rather than storage details. A later database-backed repository can implement the same methods and be injected into the service without changing its business rules. Capstone remains one deployable modular monolith: its layers are separated in code but run together as one FastAPI application.

FastAPI generates `/openapi.json` from route declarations, response models, and Pydantic field schemas; Swagger UI at `/docs` renders that OpenAPI document.

## Tests

```bash
python -m pytest -q
```