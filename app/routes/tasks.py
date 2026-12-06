from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.task import Task
from app.schemas.task import (
    PaginatedTaskResponse,
    TaskCreate,
    TaskPriority,
    TaskResponse,
    TaskStatus,
    TaskUpdate,
)
from app.services.task_service import (
    create_task,
    delete_task,
    get_task_by_id,
    get_tasks_paginated,
    update_task,
)

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
)


def _get_task_or_404(db: Session, task_id: int) -> Task:
    """Return a task by ID or raise HTTP 404 when it does not exist."""
    task = get_task_by_id(db=db, task_id=task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return task


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
)
def create_new_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
) -> Task:
    """Validate and persist a new task, returning the created record."""
    return create_task(db=db, task_data=task_data)


@router.get(
    "/",
    response_model=PaginatedTaskResponse,
    summary="List tasks with pagination, filtering, and search",
)
def list_tasks(
    page: int = Query(default=1, ge=1, description="Page number (1-indexed)."),
    page_size: int = Query(default=10, ge=1, le=100, description="Number of tasks per page (1-100)."),
    status: TaskStatus | None = Query(default=None, description="Filter tasks by status."),
    priority: TaskPriority | None = Query(default=None, description="Filter tasks by priority."),
    search: str | None = Query(default=None, min_length=1, max_length=150, description="Case-insensitive title search."),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Retrieve a paginated list of tasks with optional filtering and title search."""
    return get_tasks_paginated(
        db=db,
        page=page,
        page_size=page_size,
        status=status,
        priority=priority,
        search=search,
    )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Retrieve a task by ID",
)
def retrieve_task(
    task_id: int,
    db: Session = Depends(get_db),
) -> Task:
    """Retrieve a single task by ID or raise 404 if not found."""
    return _get_task_or_404(db=db, task_id=task_id)


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update a task by ID",
)
def update_existing_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
) -> Task:
    """Update supplied fields on an existing task or raise 404 if not found."""
    task = _get_task_or_404(db=db, task_id=task_id)
    return update_task(db=db, task=task, task_data=task_data)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task by ID",
)
def remove_task(
    task_id: int,
    db: Session = Depends(get_db),
) -> Response:
    """Delete an existing task by ID or raise 404 if not found."""
    task = _get_task_or_404(db=db, task_id=task_id)
    delete_task(db=db, task=task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
