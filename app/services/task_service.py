from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


def create_task(db: Session, task_data: TaskCreate) -> Task:
    """Create and persist a new task record in the database."""
    new_task = Task(**task_data.model_dump())
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


def get_all_tasks(db: Session) -> list[Task]:
    """Return all tasks ordered from newest to oldest."""
    statement = select(Task).order_by(Task.id.desc())
    return list(db.scalars(statement).all())


def get_task_by_id(db: Session, task_id: int) -> Task | None:
    """Return a single task by primary key, or None if it does not exist."""
    return db.get(Task, task_id)


def update_task(
    db: Session,
    task: Task,
    task_data: TaskUpdate,
) -> Task:
    """Update only the fields provided on an existing task and persist changes."""
    update_data = task_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    """Delete an existing task record from the database."""
    db.delete(task)
    db.commit()


def get_tasks_paginated(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    status: str | None = None,
    priority: str | None = None,
    search: str | None = None,
) -> dict[str, Any]:
    """Return a paginated, optionally filtered and title-searched page of tasks."""
    filters = []
    if status:
        filters.append(Task.status == status)
    if priority:
        filters.append(Task.priority == priority)
    if search and search.strip():
        filters.append(Task.title.ilike(f"%{search.strip()}%"))

    total = db.scalar(select(func.count(Task.id)).where(*filters)) or 0
    total_pages = (total + page_size - 1) // page_size

    statement = (
        select(Task)
        .where(*filters)
        .order_by(Task.created_at.desc(), Task.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = list(db.scalars(statement).all())

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }
