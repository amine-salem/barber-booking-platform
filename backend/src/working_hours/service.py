from fastapi import HTTPException, status
from sqlalchemy.orm import Session 
from sqlalchemy.exc import IntegrityError
from typing  import List

from src.stores.repository import StoreRepository
from src.working_hours.repository import WorkingHourRepository
from src.working_hours.schemas.working_hour import (WorkingHourCreateRequest,
                                                    WorkingHourResponse,
                                                    WorkingHourUpdateRequest)


class WorkingHourService:
    def __init__(self, 
                 hours_repository: WorkingHourRepository,
                 store_repository: StoreRepository):
        self.repository = hours_repository
        self.store_repository = store_repository
        
    
    def create_working_hour(self,
                            store_id: str, 
                            user_id: str, 
                            request: WorkingHourCreateRequest) -> WorkingHourResponse:
        
        store = self.store_repository.get_store_by_id(store_id)
        if not store:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Store not found") 
        
        if str(store.owner_id) != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="only owner can set working hour")
        
        hours_data = {
            "store_id": store_id,
            "barber_id": request.barber_id,
            "day_of_week": request.day_of_week,
            "start_time": request.start_time,
            "end_time": request.end_time
        }

        try:
            hours = self.repository.create(hours_data)
            return WorkingHourResponse.model_validate(hours)
        except IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Working hours already exist for this store/barber on this day"
            )
    
    def get_store_working_hours(self, store_id: str) -> List[WorkingHourResponse]:
        store = self.store_repository.get_store_by_id(store_id)
        if not store:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Store not found")

        hours = self.repository.get_by_store_level_hours(store_id)
        return [WorkingHourResponse.model_validate(hour) for hour in hours]
    

    def get_barber_working_hours(self, store_id: str, barber_id: str) -> List[WorkingHourResponse]:
        store = self.store_repository.get_store_by_id(store_id)
        if not store:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Store not found")
        
        hours = self.repository.get_by_barber(store_id, barber_id)
        return [WorkingHourResponse.model_validate(hour) for hour in hours]
    
    
    def update_working_hour(self, 
                            store_id: str,
                            user_id:str,
                            hours_id: str,
                            request: WorkingHourUpdateRequest) -> WorkingHourResponse:
        
        store = self.store_repository.get_store_by_id(store_id)
        if not store:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Store not found") 
        
        if str(store.owner_id) != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="only owner can set working hour")
        
        hours = self.repository.get_by_id(hours_id)
        if not hours:
            raise HTTPException(status_code= status.HTTP_404_NOT_FOUND,
                                detail="Working hour not found")
        
        update_hours = request.model_dump(exclude_unset=True)
        for field, value in update_hours.items():
            setattr(hours, field, value)

        if hours.start_time >= hours.end_time:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="end_time must be after start_time")

        updated_hours = self.repository.update(hours)
        return WorkingHourResponse.model_validate(updated_hours)
    
    def delete_working_hour(self, 
                            hours_id: str, 
                            store_id: str, 
                            user_id: str) -> WorkingHourResponse:
         
        store = self.store_repository.get_store_by_id(store_id)
        if not store:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Store not found") 
        
        if str(store.owner_id) != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="only owner can set working hour")
        
        hours = self.repository.get_by_id(hours_id)
        if not hours:
            raise HTTPException(status_code= status.HTTP_404_NOT_FOUND,
                                detail="Working hour not found")
        self.repository.delete(hours)