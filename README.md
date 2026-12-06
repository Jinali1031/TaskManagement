# Task Management API

A RESTful Task Management API built using Python, FastAPI, SQLAlchemy, SQLite, and Pydantic.

## Features

- Create, retrieve, update, and delete tasks.
- Manage task status: `pending`, `in_progress`, `completed`.
- Manage task priority: `low`, `medium`, `high`.
- Input validation using Pydantic (including non-blank title validation).
- SQLite database integration using SQLAlchemy 2.0.
- Proper HTTP status codes and error handling (`201`, `200`, `204`, `404`, `422`).
- Automated tests using Pytest and FastAPI `TestClient` with an isolated in-memory SQLite database.
- Interactive API documentation using Swagger UI and ReDoc.

## Tech Stack

- Python 3.11
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic & Pydantic Settings
- Pytest
- HTTPX
- Uvicorn

## Project Structure

```text
TaskManagement/
├── app/
│   ├── core/
│   │   └── config.py
│   ├── db/
│   │   ├── base.py
│   │   └── session.py
│   ├── models/
│   │   └── task.py
│   ├── schemas/
│   │   └── task.py
│   ├── services/
│   │   └── task_service.py
│   ├── routes/
│   │   └── tasks.py
│   └── main.py
├── tests/
│   ├── conftest.py
│   └── test_tasks.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```powershell
git clone YOUR_GITHUB_REPOSITORY_URL
cd TaskManagement
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
pip install -r requirements.txt
```

### 5. Configure environment variables

Copy `.env.example` to `.env` and update the values if needed:

```powershell
Copy-Item .env.example .env
```

### 6. Run the application

```powershell
uvicorn app.main:app --reload
```

## API Documentation

After starting the application, open:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health Check: http://127.0.0.1:8000/health

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health` | Service health check |
| POST | `/tasks/` | Create a task |
| GET | `/tasks/` | Retrieve all tasks |
| GET | `/tasks/{task_id}` | Retrieve a task by ID |
| PUT | `/tasks/{task_id}` | Update a task by ID |
| DELETE | `/tasks/{task_id}` | Delete a task by ID |

## Example Request

Create a task (`POST /tasks/`):

```json
{
  "title": "Learn FastAPI",
  "description": "Build a REST API",
  "status": "pending",
  "priority": "high"
}
```

## Run Automated Tests

```powershell
pytest -v
```

The test suite covers CRUD operations, Pydantic validation, partial updates, and 404 error handling against an isolated in-memory SQLite database.

## Test Results

`11 passed` (`pytest -v`).

## License

MIT
