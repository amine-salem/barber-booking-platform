from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional

class WorkingHourCreateRequest(BaseModel):
    start_time: str = Field(...)
    end_time: str = Field(...)
    day_of_week: int = Field(..., gt=0, le=6)

class WorkingHourUpdateRequest(BaseModel):
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    day_of_week: Optional[int] = Field(None, gt=0, le=6)
    is_active: Optional[bool] = None

class WorkingHourResponse(BaseModel):
    id: UUID
    store_id: UUID
    barber_id: Optional[UUID] = None
    day_of_week: int
    start_time: str
    end_time: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True