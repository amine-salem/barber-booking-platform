#get working hour endpoint 
from fastapi import APIRouter, status,Depends
from typing import List

from src.core.database import get_db
from src.core.dependencies import get_current_user_id, get_hours_service
from src.working_hours.service import WorkingHourService
from src.working_hours.schemas.working_hour import (WorkingHourCreateRequest,
                                                    WorkingHourResponse,
                                                    WorkingHourUpdateRequest)

router = APIRouter()

@router.post("", response_model=WorkingHourResponse, status_code=status.HTTP_201_CREATED)
def create_working_hour(store_id: str,
                        request: WorkingHourCreateRequest,
                        user_id: str = Depends(get_current_user_id),
                        service: WorkingHourService = Depends(get_hours_service)):
    return service.create_working_hour(store_id, user_id, request)



@router.get("", response_model=List[WorkingHourResponse])
def get_store_working_hours(store_id: str, 
                            service: WorkingHourService = Depends(get_hours_service)):
    return service.get_store_working_hours(store_id)


@router.get("/barbers/{barber_id}", response_model=List[WorkingHourResponse])
def get_barber_working_hours(store_id: str,
                             barber_id: str,
                             service: WorkingHourService = Depends(get_hours_service)):
    return service.get_barber_working_hours(store_id, barber_id)


@router.patch("/{hours_id}", response_model=WorkingHourResponse)
def update_working_hour(store_id: str,
                        hours_id: str,
                        request: WorkingHourUpdateRequest,
                        user_id: str = Depends(get_current_user_id),
                        service: WorkingHourService = Depends(get_hours_service)):
    return service.update_working_hour(store_id, user_id, hours_id, request)



@router.delete("/{hours_id}")
def delete_working_hour(store_id: str,
                        hours_id: str,
                        user_id: str = Depends(get_current_user_id),
                        service: WorkingHourService = Depends(get_hours_service)):
    service.delete_working_hour(hours_id, store_id, user_id)