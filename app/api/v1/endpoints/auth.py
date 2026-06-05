from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import Role
from app.crud import user as crud_user
from app.core import security
from app.schemas.user import Token, UserCreate, User
from app.api.deps import get_current_user, require_role
from pydantic import BaseModel

router = APIRouter()


class LoginSchema(BaseModel):
    email: str
    password: str


class RegisterSchema(BaseModel):
    email: str
    password: str
    full_name: str | None = None
    roles: list[str] = ["CREATOR"]  # default role is CREATOR


@router.post("/login", response_model=Token)
async def login(data: LoginSchema, db: Session = Depends(get_db)):
    """Login and get JWT token."""
    user = crud_user.authenticate(db, email=data.email, password=data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    elif not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )
    return {
        "access_token": security.create_access_token(user.id),
        "token_type": "bearer",
    }


@router.post("/register", response_model=User)
async def register(
    data: RegisterSchema,
    db: Session = Depends(get_db),
    # Only ADMIN can create new users
    current_user: Any = Depends(require_role("ADMIN")),
):
    """Register a new user (Admin only). Assigns specified roles."""
    existing = crud_user.get_by_email(db, email=data.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists.",
        )
    user_in = UserCreate(email=data.email, password=data.password, full_name=data.full_name)
    new_user = crud_user.create(db, obj_in=user_in)

    # Assign roles
    for role_name in data.roles:
        role = db.query(Role).filter(Role.name == role_name.upper()).first()
        if role and role not in new_user.roles:
            new_user.roles.append(role)

    db.commit()
    db.refresh(new_user)
    return new_user


@router.get("/me", response_model=User)
async def read_current_user(current_user: Any = Depends(get_current_user)):
    """Get the currently logged-in user's info."""
    return current_user
