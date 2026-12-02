from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from .security import decode_token
from src.core.database import get_db

from src.users.repository import UserRepository
from src.services.repository import ServiceRepository
from src.working_hours.repository import WorkingHourRepository
from src.stores.repository import StoreRepository
from src.store_staff.service import StoreStaffService

security = HTTPBearer()

async def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    token = credentials.credentials

    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid or expire token")
    
    user_id: Optional[str] = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid token payload")

    return user_id

# service factories

def get_user_service(db: Session = Depends(get_db)):
    from src.users.service import UserService
    return UserService(user_repository= UserRepository(db))

def get_store_service(db: Session = Depends(get_db)):
    from src.stores.service import StoreService
    return StoreService(
        store_repository= StoreRepository(db),
        user_repository= UserRepository(db),
        service_repository= ServiceRepository(db),
        working_hours_repository= WorkingHourRepository(db),
        store_staff_repo= StoreStaffRepository(db)
    )

def get_service_service(db: Session = Depends(get_db)):
    from src.services.service import ServiceService
    return ServiceService(
        service_repository= ServiceRepository(db),
        store_repository= StoreRepository(db)
    )

def get_hours_service(db: Session = Depends(get_db)):
    from src.working_hours.service import WorkingHourService
    return WorkingHourService(
        hours_repository= WorkingHourRepository(db),
        store_repository= StoreRepository(db)
    )

from src.bookings.service import BookingService
from src.bookings.repository import BookingRepository
from src.store_staff.repository import StoreStaffRepository

def get_booking_service(db: Session = Depends(get_db)):
    return BookingService(
        booking_repository=BookingRepository(db),
        store_staff_repository=StoreStaffRepository(db),
        service_repository=ServiceRepository(db),
        working_hours_repository=WorkingHourRepository(db),
        store_repository=StoreRepository(db),
    )


def get_store_staff_service(db: Session = Depends(get_db)):
    return StoreStaffService(
        store_staff_repository=StoreStaffRepository(db),
        store_repository=StoreRepository(db),
        user_repository=UserRepository(db),
    )