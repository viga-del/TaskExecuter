from pydantic import BaseModel, Field
from typing import Any, Optional
from enum import Enum
from datetime import datetime


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    VALIDATED = "validated"


class SubTask(BaseModel):
    id: str
    description: str
    tool: Optional[str] = None          # tool to use, if any
    depends_on: list[str] = Field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None


class TaskPlan(BaseModel):
    goal: str
    subtasks: list[SubTask]
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ValidationResult(BaseModel):
    passed: bool
    score: float = Field(ge=0.0, le=1.0)
    feedback: str
    suggestions: list[str] = Field(default_factory=list)


class AgentResponse(BaseModel):
    agent: str
    content: Any
    success: bool
    error: Optional[str] = None
