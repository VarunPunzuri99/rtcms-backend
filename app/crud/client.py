from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientUpdate

def get(db: Session, id: int) -> Optional[Client]:
    return db.query(Client).filter(Client.id == id).first()

def get_multi(
    db: Session, *, skip: int = 0, limit: int = 100
) -> List[Client]:
    return db.query(Client).offset(skip).limit(limit).all()

def create_with_owner(
    db: Session, *, obj_in: ClientCreate, created_by_id: int
) -> Client:
    db_obj = Client(
        name=obj_in.name,
        company=obj_in.company,
        email=obj_in.email,
        phone=obj_in.phone,
        address=obj_in.address,
        is_active=obj_in.is_active,
        created_by_id=created_by_id,
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

def update(
    db: Session, *, db_obj: Client, obj_in: ClientUpdate
) -> Client:
    update_data = obj_in.model_dump(exclude_unset=True)
    for field in update_data:
        setattr(db_obj, field, update_data[field])
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

def remove(db: Session, *, id: int) -> Client:
    obj = db.query(Client).get(id)
    db.delete(obj)
    db.commit()
    return obj
