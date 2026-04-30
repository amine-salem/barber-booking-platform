from pydantic import BaseModel, UUID4

class AddBarberRequest(BaseModel):
    barber_id: UUID4

class StaffResponse(BaseModel):
    id: UUID4
    store_id: UUID4
    barber_id: UUID4
    is_active: bool

    class Config:
        from_attributes = True