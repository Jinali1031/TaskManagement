from fastapi.testclient import TestClient


def test_create_task(client: TestClient) -> None:
    """Creating a task with valid data returns 201 and the persisted record."""
    response = client.post(
        "/tasks/",
        json={
            "title": "Learn FastAPI",
            "description": "Build a task management REST API",
            "status": "in_progress",
            "priority": "high",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Learn FastAPI"
    assert data["description"] == "Build a task management REST API"
    assert data["status"] == "in_progress"
    assert data["priority"] == "high"
    assert "created_at" in data
    assert "updated_at" in data


def test_create_task_invalid_status(client: TestClient) -> None:
    """Creating a task with an unsupported status returns 422."""
    response = client.post(
        "/tasks/",
        json={
            "title": "Invalid status task",
            "status": "started",
        },
    )

    assert response.status_code == 422


def test_create_task_invalid_priority(client: TestClient) -> None:
    """Creating a task with an unsupported priority returns 422."""
    response = client.post(
        "/tasks/",
        json={
            "title": "Invalid priority task",
            "priority": "urgent",
        },
    )

    assert response.status_code == 422


def test_list_tasks(client: TestClient) -> None:
    """Listing tasks returns [] when empty and newest-first records once populated."""
    empty_response = client.get("/tasks/")
    assert empty_response.status_code == 200
    assert empty_response.json() == []

    client.post("/tasks/", json={"title": "First task"})
    client.post("/tasks/", json={"title": "Second task"})

    response = client.get("/tasks/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["title"] == "Second task"
    assert data[1]["title"] == "First task"


def test_retrieve_existing_task(client: TestClient) -> None:
    """Retrieving an existing task by ID returns 200 and the task details."""
    create_response = client.post("/tasks/", json={"title": "Fetch me"})
    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == "Fetch me"


def test_retrieve_missing_task(client: TestClient) -> None:
    """Retrieving a nonexistent task returns 404."""
    response = client.get("/tasks/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_update_task(client: TestClient) -> None:
    """Updating a task replaces supplied fields and returns 200."""
    create_response = client.post(
        "/tasks/",
        json={"title": "Initial title", "priority": "low"},
    )
    task_id = create_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Updated title",
            "status": "completed",
            "priority": "high",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated title"
    assert data["status"] == "completed"
    assert data["priority"] == "high"


def test_partial_update_preserves_description(client: TestClient) -> None:
    """Updating only title keeps the existing description untouched."""
    create_response = client.post(
        "/tasks/",
        json={
            "title": "Original title",
            "description": "Keep this description",
        },
    )
    task_id = create_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={"title": "New title"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New title"
    assert data["description"] == "Keep this description"


def test_update_missing_task(client: TestClient) -> None:
    """Updating a nonexistent task returns 404."""
    response = client.put(
        "/tasks/9999",
        json={"title": "Updated"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_delete_task(client: TestClient) -> None:
    """Deleting a task returns 204 and removes it from subsequent GETs."""
    create_response = client.post("/tasks/", json={"title": "Delete this task"})
    task_id = create_response.json()["id"]

    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204

    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 404


def test_delete_missing_task(client: TestClient) -> None:
    """Deleting a nonexistent task returns 404."""
    response = client.delete("/tasks/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"
