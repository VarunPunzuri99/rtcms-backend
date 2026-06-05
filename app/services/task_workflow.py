"""
Task workflow state machine and permission rules.
JIRA-style revision flow: IN_REVIEW → IN_PROGRESS (with notes), not a separate rejected column.
"""
from app.models.task import TaskInstance, TaskStatus
from app.models.user import User

ALLOWED_TRANSITIONS: dict[TaskStatus, list[TaskStatus]] = {
    TaskStatus.PENDING: [TaskStatus.IN_PROGRESS],
    TaskStatus.IN_PROGRESS: [TaskStatus.IN_REVIEW],
    TaskStatus.IN_REVIEW: [TaskStatus.COMPLETED, TaskStatus.IN_PROGRESS],
    TaskStatus.REJECTED: [TaskStatus.IN_PROGRESS, TaskStatus.IN_REVIEW],  # legacy records
    TaskStatus.COMPLETED: [],
}


def is_admin_or_manager(user: User) -> bool:
    role_names = {role.name for role in user.roles}
    return "ADMIN" in role_names or "MANAGER" in role_names


def user_can_view_task(user: User, task: TaskInstance) -> bool:
    if is_admin_or_manager(user):
        return True
    if task.assignee_id == user.id or task.reviewer_id == user.id:
        return True
    return False


def filter_tasks_query_for_user(query, user: User):
    role_names = {role.name for role in user.roles}
    if "ADMIN" in role_names or "MANAGER" in role_names:
        return query
    if "CREATOR" in role_names and "REVIEWER" in role_names:
        return query.filter(
            (TaskInstance.assignee_id == user.id) | (TaskInstance.reviewer_id == user.id)
        )
    if "CREATOR" in role_names:
        return query.filter(TaskInstance.assignee_id == user.id)
    if "REVIEWER" in role_names:
        return query.filter(TaskInstance.reviewer_id == user.id)
    return query.filter(False)


def _is_revision_return(current: TaskStatus, new_status: TaskStatus) -> bool:
    """Reviewer sends task back to assignee for rework (IN_REVIEW → IN_PROGRESS)."""
    return current == TaskStatus.IN_REVIEW and new_status == TaskStatus.IN_PROGRESS


def validate_transition(
    task: TaskInstance,
    new_status: TaskStatus,
    current_user: User,
    rejection_reason: str | None = None,
    *,
    require_revision_note: bool = True,
) -> None:
    current = TaskStatus(task.status) if isinstance(task.status, str) else task.status
    override = is_admin_or_manager(current_user)

    if not override:
        allowed = ALLOWED_TRANSITIONS.get(current, [])
        if new_status not in allowed:
            raise ValueError(
                f"Invalid transition: {current.value} → {new_status.value}. "
                f"Allowed: {', '.join(s.value for s in allowed) or 'none'}"
            )

    # Task locked during review — assignee cannot change status while IN_REVIEW
    if (
        not override
        and current == TaskStatus.IN_REVIEW
        and task.assignee_id == current_user.id
        and task.reviewer_id != current_user.id
        and not _is_revision_return(current, new_status)
    ):
        raise ValueError("Task is locked while under review. Wait for reviewer action.")

    # Reviewer returns task for revision (IN_REVIEW → IN_PROGRESS)
    if _is_revision_return(current, new_status):
        if not override and task.reviewer_id != current_user.id:
            raise ValueError("Only the assigned reviewer can request revisions.")
        if task.assignee_id == current_user.id and not override:
            raise ValueError("You cannot review your own task.")
        if require_revision_note and (not rejection_reason or not rejection_reason.strip()):
            raise ValueError("Revision notes are required.")
        return

    # Reviewer approves (IN_REVIEW → COMPLETED)
    if new_status == TaskStatus.COMPLETED:
        if not override and task.reviewer_id != current_user.id:
            raise ValueError("Only the assigned reviewer can approve this task.")
        if task.assignee_id == current_user.id and not override:
            raise ValueError("You cannot review your own task.")
        return

    # Assignee: start work or submit for review
    if new_status in (TaskStatus.IN_PROGRESS, TaskStatus.IN_REVIEW):
        if not override and task.assignee_id != current_user.id:
            raise ValueError("Only the assignee can start or submit this task.")

    if new_status == TaskStatus.IN_REVIEW:
        if task.assignee_id and task.assignee_id == task.reviewer_id:
            raise ValueError("Assignee and reviewer must be different users.")


def get_allowed_next_statuses(task: TaskInstance, user: User) -> list[str]:
    current = TaskStatus(task.status) if isinstance(task.status, str) else task.status
    if is_admin_or_manager(user):
        return [s.value for s in TaskStatus if s != current and s != TaskStatus.REJECTED]
    candidates = ALLOWED_TRANSITIONS.get(current, [])
    result = []
    for status in candidates:
        if status == TaskStatus.REJECTED:
            continue
        try:
            validate_transition(task, status, user, require_revision_note=False)
            result.append(status.value)
        except ValueError:
            pass
    return result
