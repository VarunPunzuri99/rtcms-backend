from typing import Optional, List
from pydantic import BaseModel, EmailStr

class RoleBase(BaseModel):
    name: str

class Role(RoleBase):
    id: int
    permissions: Optional[str] = None

    class Config:
        from_attributes = True

class UserBase(BaseModel):
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = True
    full_name: Optional[str] = None

class UserCreate(UserBase):
    email: EmailStr
    password: str
    roles: List[str] = []

class UserUpdate(UserBase):
    password: Optional[str] = None
    roles: Optional[List[str]] = None

class User(UserBase):
    id: int
    roles: List[Role] = []

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenPayload(BaseModel):
    sub: Optional[int] = None
