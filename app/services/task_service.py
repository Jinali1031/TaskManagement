from sqlalchemy import select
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
