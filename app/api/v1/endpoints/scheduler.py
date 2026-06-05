from typing import Any
from fastapi import APIRouter, Depends
from app.api import deps
from app.services.scheduler import generate_recurring_tasks
from app.models.user import User

router = APIRouter()

@router.post("/run", response_model=dict)
def trigger_scheduler(
    current_user: User = Depends(deps.get_current_active_admin),
) -> Any:
    """
    Manually trigger the recurring task generation logic (Admin only).
    """
    count = generate_recurring_tasks()
    return {"message": "Scheduler execution complete", "spawned_count": count}
