from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

TaskStatus = Literal["pending", "in_progress", "completed"]
TaskPriority = Literal["low", "medium", "high"]


def _validate_non_blank_title(value: str | None) -> str | None:
    """Strip surrounding whitespace and reject blank task titles."""
    if value is None:
        return None
    stripped = value.strip()
    if not stripped:
        raise ValueError("Title cannot be blank or whitespace only.")
    return stripped


class TaskCreate(BaseModel):
    """Schema for validating new task creation requests."""

    title: str = Field(
        min_length=1,
        max_length=150,
        description="Short summary of the task (1-150 characters).",
    )
    description: str | None = Field(
        default=None,
        description="Optional detailed description of the task.",
    )
    status: TaskStatus = Field(
        default="pending",
        description="Current workflow status of the task.",
    )
    priority: TaskPriority = Field(
        default="medium",
        description="Task priority level.",
    )

    @field_validator("title")
    @classmethod
    def check_title_not_blank(cls, value: str) -> str:
        validated = _validate_non_blank_title(value)
        assert validated is not None
        return validated


class TaskUpdate(BaseModel):
    """Schema for validating task update requests."""

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=150,
        description="Updated task title (1-150 characters).",
    )
    description: str | None = Field(
        default=None,
        description="Updated task description.",
    )
    status: TaskStatus | None = Field(
        default=None,
        description="Updated workflow status.",
    )
    priority: TaskPriority | None = Field(
        default=None,
        description="Updated priority level.",
    )

    @field_validator("title")
    @classmethod
    def check_title_not_blank(cls, value: str | None) -> str | None:
        return _validate_non_blank_title(value)


class TaskResponse(BaseModel):
    """Schema for serializing task records in API responses."""

    id: int
    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedTaskResponse(BaseModel):
    """Schema for paginated task list responses with metadata."""

    items: list[TaskResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
