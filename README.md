# Task Management API

A RESTful Task Management API built using Python, FastAPI, SQLAlchemy, SQLite, and Pydantic.

## Features

- Create, retrieve, update, and delete tasks.
- Manage task status: `pending`, `in_progress`, `completed`.
- Manage task priority: `low`, `medium`, `high`.
- Pagination with configurable page size.
- Filter tasks by status and priority.
- Case-insensitive search by task title.
- Combine pagination, filtering, and search.
- Input validation using Pydantic and FastAPI.
- SQLite database integration using SQLAlchemy 2.0.
- Proper HTTP error handling.
- Automated tests using Pytest and FastAPI `TestClient`.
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
├── README.md
└── requirements.txt
```

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/Jinali1031/TaskManagement.git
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
| GET | `/tasks/` | Retrieve tasks with pagination and filters |
| GET | `/tasks/{task_id}` | Retrieve a task |
| PUT | `/tasks/{task_id}` | Update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

## Pagination, Filtering and Search

The `GET /tasks/` endpoint supports the following query parameters:

| Parameter | Description | Default |
| --- | --- | --- |
| `page` | Page number (minimum 1) | `1` |
| `page_size` | Tasks per page (1–100) | `10` |
| `status` | Filter by task status (`pending`, `in_progress`, `completed`) | `None` |
| `priority` | Filter by task priority (`low`, `medium`, `high`) | `None` |
| `search` | Case-insensitive task title search (1–150 characters) | `None` |

### Example Requests

Retrieve the first page:

```http
GET /tasks/?page=1&page_size=10
```

Filter by status:

```http
GET /tasks/?status=pending
```

Filter by priority:

```http
GET /tasks/?priority=high
```

Search by title:

```http
GET /tasks/?search=meeting
```

Combine filters:

```http
GET /tasks/?status=pending&priority=high&search=meeting&page=1&page_size=5
```

### Example Paginated Response

```json
{
  "items": [
    {
      "id": 1,
      "title": "Prepare meeting report",
      "description": "Prepare the weekly report",
      "status": "pending",
      "priority": "high",
      "created_at": "2026-12-06T10:30:00",
      "updated_at": "2026-12-06T10:30:00"
    }
  ],
  "total": 25,
  "page": 1,
  "page_size": 10,
  "total_pages": 3
}
```

### Example Create Task Request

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

## Test Results

19 automated tests passed, covering:

- CRUD operations.
- Request validation.
- Pagination and page navigation.
- Status and priority filtering.
- Case-insensitive title search.
- Combined filters.
- Error handling and missing resources.

## License

MIT
