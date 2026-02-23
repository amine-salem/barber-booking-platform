from fastapi import APIRouter, status, Depends
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.core.dependencies import get_current_user_id
from .domain.models import User
from .schemas.user import UserRegisterRequest, UserLoginRequest, TokenResponse, UserResponse
from .service import UserService

router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(request: UserRegisterRequest, db: Session = Depends(get_db)):
    service = UserService(db)
    return service.register(request)


@router.post("/login", response_model=TokenResponse)
def login(request: UserLoginRequest, db: Session = Depends(get_db)):
    service = UserService(db)
    return service.login(request)


@router.patch("/upgrade-to-owner", response_model=UserResponse)
def upgrade_to_owner(user_id: str = Depends(get_current_user_id), db: Session = Depends(get_db)):
    service = UserService(db)
    return service.upgrade_to_owner(user_id)
