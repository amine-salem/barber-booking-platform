from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from .domain.models import User
from .schemas.user import (UserRegisterRequest, 
                           UserLoginRequest, 
                           UserResponse,
                           UserRole,
                           TokenResponse)
from .repository import UserRepository
from src.core.security import hashing_password, verify_password, create_access_token

class UserService:
    def __init__(self,
                 user_repository = UserRepository):
        self.repository = user_repository


    def register(self, request: UserRegisterRequest) -> User:
        existing_user = self.repository.get_user_by_email(request.email)
        if existing_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="Email already registred")
        
        password_hash = hashing_password(request.password)
        user_data = {
            "email": request.email,
            "password_hashed": password_hash,
            "full_name": request.full_name,
            "phone": request.phone
        }

        user = self.repository.create(user_data)
        return UserResponse.model_validate(user)
    

    def login(self, request: UserLoginRequest) -> TokenResponse:
        user = self.repository.get_user_by_email(request.email)
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="Invalid credentials")
        
        if not verify_password(request.password, user.password_hashed):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="Invalid credentials")
        
        access_token = create_access_token(data={"sub":str(user.id)})

        return TokenResponse(access_token=access_token,
                             user= UserResponse.model_validate(user))       
    
    
    def upgrade_to_owner(self, user_id: str) -> Optional[User]:
        user = self.repository.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="User not found")

        user.role = UserRole.OWNER
        user = self.repository.update(user)

        return UserResponse.model_validate(user)
        