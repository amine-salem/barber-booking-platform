from fastapi import APIRouter, status, Depends

from src.core.database import get_db
from src.core.dependencies import get_current_user_id, get_user_service
from .domain.models import User
from .schemas.user import UserRegisterRequest, UserLoginRequest, TokenResponse, UserResponse
from .service import UserService

router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(request: UserRegisterRequest, 
             service: UserService = Depends(get_user_service)):
    return service.register(request)


@router.post("/login", response_model=TokenResponse)
def login(request: UserLoginRequest, 
          service: UserService = Depends(get_user_service)):
    return service.login(request)


@router.patch("/upgrade-to-owner", response_model=UserResponse)
def upgrade_to_owner(user_id: str = Depends(get_current_user_id), 
                     service: UserService = Depends(get_user_service)):
    return service.upgrade_to_owner(user_id)
