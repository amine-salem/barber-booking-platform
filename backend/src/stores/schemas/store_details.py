from pydantic import BaseModel
from typing import List

from .store import StoreResponse
from src.services.schemas.service import ServiceResponse
from src.working_hours.schemas.working_hour import WorkingHourResponse

class StoreDetailsResponse(BaseModel):
    store: StoreResponse
    services: List[ServiceResponse]
    working_hours: List[WorkingHourResponse]