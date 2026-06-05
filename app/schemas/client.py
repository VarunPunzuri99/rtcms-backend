from typing import Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr

class ClientBase(BaseModel):
    name: Optional[str] = None
    company: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    is_active: Optional[bool] = True

class ClientCreate(ClientBase):
    name: str

class ClientUpdate(ClientBase):
    pass

class ClientInDB(ClientBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    created_by_id: Optional[int] = None

    class Config:
        from_attributes = True

class Client(ClientInDB):
    pass
