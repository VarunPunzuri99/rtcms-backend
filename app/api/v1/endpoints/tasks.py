from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from app.api import deps
from app.db.session import get_db
from app.models.task import TaskInstance, TaskTemplate, TaskStatus
from app.models.user import User
from app.schemas.task import TaskInstance as TaskInstanceSchema
from app.services.task_workflow import (
    filter_tasks_query_for_user,
    user_can_view_task,
    validate_transition,
    get_allowed_next_statuses,
)

router = APIRouter()


@router.get("/", response_model=List[TaskInstanceSchema])
def read_tasks(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """Retrieve tasks based on user role."""
    query = db.query(TaskInstance)
    query = filter_tasks_query_for_user(query, current_user)
    tasks = query.order_by(TaskInstance.created_at.desc()).offset(skip).limit(limit).all()
    return tasks


@router.get("/{task_id}/transitions")
def read_task_transitions(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """Return allowed next statuses for the current user on this task."""
    task = db.query(TaskInstance).filter(TaskInstance.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not user_can_view_task(current_user, task):
        raise HTTPException(status_code=403, detail="You do not have access to this task")
    return {"allowed_statuses": get_allowed_next_statuses(task, current_user)}


@router.get("/{task_id}", response_model=TaskInstanceSchema)
def read_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """Get a single task by ID."""
    task = db.query(TaskInstance).filter(TaskInstance.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not user_can_view_task(current_user, task):
        raise HTTPException(status_code=403, detail="You do not have access to this task")
    return task


@router.patch("/{task_id}/status", response_model=TaskInstanceSchema)
def update_task_status(
    *,
    db: Session = Depends(get_db),
    task_id: int,
    new_status: TaskStatus,
    rejection_reason: str = None,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """Update task status with state machine and role checks."""
    task = db.query(TaskInstance).filter(TaskInstance.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not user_can_view_task(current_user, task):
        raise HTTPException(status_code=403, detail="You do not have access to this task")

    try:
        validate_transition(task, new_status, current_user, rejection_reason)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    current_status = TaskStatus(task.status) if isinstance(task.status, str) else task.status

    task.status = new_status
    if new_status == TaskStatus.COMPLETED:
        task.completed_at = datetime.utcnow()
        task.rejection_reason = None
    elif (
        new_status == TaskStatus.IN_PROGRESS
        and current_status == TaskStatus.IN_REVIEW
    ):
        # Reviewer requested revisions — task returns to assignee's in-progress column
        task.rejection_reason = rejection_reason.strip() if rejection_reason else None
        task.completed_at = None
    elif new_status == TaskStatus.IN_REVIEW:
        pass  # keep revision notes visible until approved

    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.post("/generate/{template_id}", response_model=TaskInstanceSchema)
def generate_task_from_template(
    *,
    db: Session = Depends(get_db),
    template_id: int,
    current_user: User = Depends(deps.require_role("ADMIN", "MANAGER")),
) -> Any:
    """Manually trigger task generation from a template (Admin/Manager only)."""
    template = db.query(TaskTemplate).filter(TaskTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    new_task = TaskInstance(
        template_id=template.id,
        title=f"{template.title} - {datetime.now().strftime('%Y-%m-%d')}",
        description=template.description,
        assignee_id=template.default_assignee_id,
        reviewer_id=template.default_reviewer_id,
        status=TaskStatus.PENDING,
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task
