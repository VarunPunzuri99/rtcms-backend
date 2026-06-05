from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api import deps
from app.db.session import get_db
from app.models.task import TaskTemplate
from app.models.user import User
from app.schemas.task import TaskTemplate as TaskTemplateSchema, TaskTemplateCreate, TaskTemplateUpdate

router = APIRouter()

@router.get("/", response_model=List[TaskTemplateSchema])
def read_templates(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Retrieve task templates.
    """
    templates = db.query(TaskTemplate).offset(skip).limit(limit).all()
    return templates

@router.post("/", response_model=TaskTemplateSchema)
def create_template(
    *,
    db: Session = Depends(get_db),
    template_in: TaskTemplateCreate,
    current_user: User = Depends(deps.require_role("MANAGER")),
) -> Any:
    """
    Create new task template (Manager/Admin only).
    """
    template = TaskTemplate(
        **template_in.model_dump(),
        created_by_id=current_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    return template

@router.put("/{template_id}", response_model=TaskTemplateSchema)
def update_template(
    *,
    db: Session = Depends(get_db),
    template_id: int,
    template_in: TaskTemplateUpdate,
    current_user: User = Depends(deps.require_role("MANAGER")),
) -> Any:
    """
    Update a task template (Manager/Admin only).
    """
    template = db.query(TaskTemplate).filter(TaskTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    update_data = template_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(template, field, value)
    
    db.add(template)
    db.commit()
    db.refresh(template)
    return template

@router.delete("/{template_id}", response_model=TaskTemplateSchema)
def delete_template(
    *,
    db: Session = Depends(get_db),
    template_id: int,
    current_user: User = Depends(deps.require_role("MANAGER")),
) -> Any:
    """
    Delete a task template (Manager/Admin only).
    """
    template = db.query(TaskTemplate).filter(TaskTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    db.delete(template)
    db.commit()
    return template
