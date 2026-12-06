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
    """Listing tasks returns paginated metadata when empty and newest-first items when populated."""
    empty_response = client.get("/tasks/")
    assert empty_response.status_code == 200
    assert empty_response.json() == {
        "items": [],
        "total": 0,
        "page": 1,
        "page_size": 10,
        "total_pages": 0,
    }

    client.post("/tasks/", json={"title": "Task 1"})
    client.post("/tasks/", json={"title": "Task 2"})

    response = client.get("/tasks/")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    assert data["items"][0]["title"] == "Task 2"
    assert data["items"][1]["title"] == "Task 1"
    assert data["total"] == 2
    assert data["page"] == 1
    assert data["page_size"] == 10
    assert data["total_pages"] == 1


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


def test_task_pagination(client: TestClient) -> None:
    """Pagination limits returned items and calculates total pages accurately."""
    for i in range(1, 6):
        client.post("/tasks/", json={"title": f"Task {i}"})

    response = client.get("/tasks/?page=1&page_size=2")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    assert data["total"] == 5
    assert data["page"] == 1
    assert data["page_size"] == 2
    assert data["total_pages"] == 3


def test_task_second_page(client: TestClient) -> None:
    """Requesting page 2 returns the next slice without duplicating page 1 items."""
    for i in range(1, 6):
        client.post("/tasks/", json={"title": f"Task {i}"})

    page_1 = client.get("/tasks/?page=1&page_size=2").json()
    response = client.get("/tasks/?page=2&page_size=2")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    assert data["page"] == 2
    assert data["total"] == 5
    assert data["total_pages"] == 3
    page_1_ids = {item["id"] for item in page_1["items"]}
    page_2_ids = {item["id"] for item in data["items"]}
    assert page_1_ids.isdisjoint(page_2_ids)


def test_filter_tasks_by_status(client: TestClient) -> None:
    """Status query parameter filters returned tasks to matching status."""
    client.post("/tasks/", json={"title": "Task 1", "status": "pending"})
    client.post("/tasks/", json={"title": "Task 2", "status": "completed"})

    response = client.get("/tasks/?status=pending")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["status"] == "pending"


def test_filter_tasks_by_priority(client: TestClient) -> None:
    """Priority query parameter filters returned tasks to matching priority."""
    client.post("/tasks/", json={"title": "Task 1", "priority": "high"})
    client.post("/tasks/", json={"title": "Task 2", "priority": "low"})

    response = client.get("/tasks/?priority=high")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["priority"] == "high"


def test_search_tasks_by_title(client: TestClient) -> None:
    """Search query parameter matches task titles case-insensitively."""
    client.post("/tasks/", json={"title": "Prepare meeting report"})
    client.post("/tasks/", json={"title": "Learn Python"})

    response = client.get("/tasks/?search=MEETING")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert "meeting" in data["items"][0]["title"].lower()


def test_combined_task_filters(client: TestClient) -> None:
    """Status, priority, search, and pagination combine cleanly in one query."""
    client.post(
        "/tasks/",
        json={
            "title": "Prepare meeting report",
            "status": "pending",
            "priority": "high",
        },
    )
    client.post(
        "/tasks/",
        json={
            "title": "Prepare meeting notes",
            "status": "completed",
            "priority": "high",
        },
    )
    client.post(
        "/tasks/",
        json={
            "title": "Learn Python",
            "status": "pending",
            "priority": "high",
        },
    )

    response = client.get(
        "/tasks/?status=pending&priority=high&search=meeting&page=1&page_size=5"
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["title"] == "Prepare meeting report"
    assert data["items"][0]["status"] == "pending"
    assert data["items"][0]["priority"] == "high"


def test_invalid_pagination_parameters(client: TestClient) -> None:
    """Out-of-range page or page_size values return HTTP 422."""
    response = client.get("/tasks/?page=0")
    assert response.status_code == 422

    response = client.get("/tasks/?page_size=101")
    assert response.status_code == 422


def test_invalid_task_filters(client: TestClient) -> None:
    """Unsupported status or priority filter values return HTTP 422."""
    response = client.get("/tasks/?status=invalid")
    assert response.status_code == 422

    response = client.get("/tasks/?priority=urgent")
    assert response.status_code == 422
