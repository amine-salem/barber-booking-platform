from uuid import UUID
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class StoreCreateRequest(BaseModel):
    name: str
    phone: str | None = None
    address: str | None = None
    description: str | None = None

class StoreUpdateRequest(BaseModel):
    name: str | None = None
    phone: str | None = None
    address: str | None = None
    description: str | None = None

class StoreResponse(BaseModel):
    id: UUID
    owner_id: UUID
    name: str
    phone: Optional[str]
    address: Optional[str]
    description: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
    