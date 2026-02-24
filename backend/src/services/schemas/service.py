from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from decimal import Decimal

class ServiceCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    price: Decimal = Field(..., gt=0, decimal_places=2)
    duration_minutes: int = Field(..., gt=0)


class ServiceUpdateRequest(BaseModel):
    name: str = Field(None, min_length=1, max_length=255)
    description: str | None = None
    price: Decimal = Field(None, gt=0, decimal_places=2)
    duration_minutes: int = Field(None, gt=0)

class ServiceResponse(BaseModel):
    id: UUID
    store_id: UUID
    name: str
    description: str | None = None
    price: float
    duration_mintues: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
