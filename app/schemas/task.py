from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime
from enum import Enum

class RecurrenceType(str, Enum):
    DAILY = "DAILY"
    WEEKLY = "WEEKLY"
    BIWEEKLY = "BIWEEKLY"
    MONTHLY = "MONTHLY"
    QUARTERLY = "QUARTERLY"
    ANNUALLY = "ANNUALLY"

class TaskStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    IN_REVIEW = "IN_REVIEW"
    COMPLETED = "COMPLETED"
    REJECTED = "REJECTED"

# --- Task Template Schemas ---

class TaskTemplateBase(BaseModel):
    client_id: int
    title: str
    description: Optional[str] = None
    recurrence_type: RecurrenceType = RecurrenceType.DAILY
    recurrence_config: Optional[str] = None
    default_assignee_id: Optional[int] = None
    default_reviewer_id: Optional[int] = None
    is_active: bool = True

class TaskTemplateCreate(TaskTemplateBase):
    pass

class TaskTemplateUpdate(TaskTemplateBase):
    client_id: Optional[int] = None
    title: Optional[str] = None

class TaskTemplate(TaskTemplateBase):
    id: int
    created_by_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# --- Task Instance Schemas ---

class TaskInstanceBase(BaseModel):
    template_id: int
    title: str
    description: Optional[str] = None
    assignee_id: Optional[int] = None
    reviewer_id: Optional[int] = None
    status: TaskStatus = TaskStatus.PENDING
    rejection_reason: Optional[str] = None
    due_date: Optional[datetime] = None

class TaskInstance(TaskInstanceBase):
    id: int
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
