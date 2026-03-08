from pydantic import BaseModel, Field, field_validator
from uuid import UUID
from datetime import datetime, time
from typing import Optional

class WorkingHourCreateRequest(BaseModel):
    day_of_week: int = Field(..., gt=0, le=6)
    start_time: time
    end_time: time
    barber_id: Optional[UUID] = None

    @field_validator("end_time")
    @classmethod
    def validate_end_after_start(cls, end_time, info):
        start_time = info.data.get("start_time")
        if end_time <= start_time:
            raise ValueError("end_time must be after the start time")
        return end_time


class WorkingHourUpdateRequest(BaseModel):
    start_time: Optional[time] = None
    end_time: Optional[time] = None

    @field_validator("end_time")
    @classmethod
    def validate_end_after_start(cls, end_time, info):
        start_time = info.data.get("start_time")
        if end_time <= start_time:
            raise ValueError("end_time must be after the start time")
        return end_time


class WorkingHourResponse(BaseModel):
    id: UUID
    store_id: UUID
    barber_id: Optional[UUID] = None
    day_of_week: int
    start_time: time
    end_time: time
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True