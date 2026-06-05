# Import all models here for Alembic to detect them
from app.db.session import Base
from app.models.user import User, Role, user_roles
from app.models.client import Client
from app.models.task import TaskTemplate, TaskInstance
