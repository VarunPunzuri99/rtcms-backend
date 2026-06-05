from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api import deps
from app.crud import client as crud_client
from app.schemas import client as schema_client
from app.db.session import get_db

router = APIRouter()

@router.get("/", response_model=List[schema_client.Client])
def read_clients(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: Any = Depends(deps.get_current_user),
) -> Any:
    """
    Retrieve clients.
    """
    clients = crud_client.get_multi(db, skip=skip, limit=limit)
    return clients

@router.post("/", response_model=schema_client.Client)
def create_client(
    *,
    db: Session = Depends(get_db),
    client_in: schema_client.ClientCreate,
    current_user: Any = Depends(deps.get_current_user),
) -> Any:
    """
    Create new client.
    """
    client = crud_client.create_with_owner(
        db=db, obj_in=client_in, created_by_id=current_user.id
    )
    return client

@router.put("/{id}", response_model=schema_client.Client)
def update_client(
    *,
    db: Session = Depends(get_db),
    id: int,
    client_in: schema_client.ClientUpdate,
    current_user: Any = Depends(deps.get_current_user),
) -> Any:
    """
    Update a client.
    """
    client = crud_client.get(db=db, id=id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    client = crud_client.update(db=db, db_obj=client, obj_in=client_in)
    return client

@router.get("/{id}", response_model=schema_client.Client)
def read_client(
    *,
    db: Session = Depends(get_db),
    id: int,
    current_user: Any = Depends(deps.get_current_user),
) -> Any:
    """
    Get client by ID.
    """
    client = crud_client.get(db=db, id=id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return client

@router.delete("/{id}", response_model=schema_client.Client)
def delete_client(
    *,
    db: Session = Depends(get_db),
    id: int,
    current_user: Any = Depends(deps.get_current_user),
) -> Any:
    """
    Delete a client.
    """
    client = crud_client.get(db=db, id=id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    client = crud_client.remove(db=db, id=id)
    return client
