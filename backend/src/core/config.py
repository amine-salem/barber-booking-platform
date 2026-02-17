from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    #database
    DATABASE_URL: str

    #jwt configuration
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 30

    #app configuration
    APP_NAME: str = "Barber Booking Platform"
    DEBUG: bool = False

    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()