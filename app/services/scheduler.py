from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.task import TaskTemplate, TaskInstance, TaskStatus
from app.db.session import SessionLocal

def generate_recurring_tasks():
    """
    Core logic to spawn task instances from templates.
    Should be run daily (e.g., at 1:00 AM).
    """
    db = SessionLocal()
    try:
        print(f"[{datetime.now()}] 🕒 Starting automated task generation...")
        
        # 1. Fetch all ACTIVE templates
        active_templates = db.query(TaskTemplate).filter(TaskTemplate.is_active == True).all()
        
        spawned_count = 0
        for template in active_templates:
            # Check if we should spawn based on recurrence
            if should_spawn_now(db, template):
                # Spawn instance
                new_task = TaskInstance(
                    template_id=template.id,
                    title=f"{template.title} - {datetime.now().strftime('%Y-%m-%d')}",
                    description=template.description,
                    assignee_id=template.default_assignee_id,
                    reviewer_id=template.default_reviewer_id,
                    status=TaskStatus.PENDING,
                    due_date=calculate_due_date(template)
                )
                db.add(new_task)
                spawned_count += 1
                print(f"  ✅ Spawned: {new_task.title} for Client ID {template.client_id}")

        db.commit()
        print(f"🚀 Generation complete. Total spawned: {spawned_count}")
        return spawned_count

    except Exception as e:
        db.rollback()
        print(f"❌ Automation failed: {e}")
        raise
    finally:
        db.close()

def should_spawn_now(db: Session, template: TaskTemplate) -> bool:
    """
    Determines if a template needs a new instance today.
    - Prevents double-spawning on the same day.
    - Checks frequency (Daily, Weekly, Monthly).
    """
    # 1. Find the latest instance for this template
    latest = db.query(TaskInstance).filter(
        TaskInstance.template_id == template.id
    ).order_by(TaskInstance.created_at.desc()).first()

    if not latest:
        return True # First time spawning

    # 2. Don't spawn if we already spawned TODAY
    if latest.created_at.date() == datetime.now().date():
        return False

    # 3. Check Frequency
    days_since = (datetime.now().date() - latest.created_at.date()).days

    if template.recurrence_type == "DAILY":
        return days_since >= 1
    
    if template.recurrence_type == "WEEKLY":
        # Usually spawn on the same day of week as the last one, or if 7 days passed
        return days_since >= 7
    
    if template.recurrence_type == "MONTHLY":
        return days_since >= 28 # Simplified month check
    
    if template.recurrence_type == "QUARTERLY":
        return days_since >= 90

    return False

def calculate_due_date(template: TaskTemplate) -> datetime:
    """
    Sets a default due date relative to creation.
    - Daily: +1 day
    - Weekly: +5 days
    - Monthly: +10 days
    """
    now = datetime.now()
    if template.recurrence_type == "DAILY":
        return now + timedelta(days=1)
    if template.recurrence_type == "WEEKLY":
        return now + timedelta(days=5)
    return now + timedelta(days=7) # Default

if __name__ == "__main__":
    generate_recurring_tasks()
