"""
Database connection and session management.
Includes retry logic for handling startup race conditions.
"""

import time
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import OperationalError

from .config import settings


# SQLAlchemy Base class for all models
Base = declarative_base()


def create_db_engine_with_retry(max_retries: int = 5, retry_delay: int = 2):
    for attempt in range(1, max_retries + 1):
        try:
            print(f"Attempting to connect to database (attempt {attempt}/{max_retries})...")
            
            engine = create_engine(
                settings.DATABASE_URL,
                pool_pre_ping=True,  # Verify connections before using them
                echo=settings.DEBUG   # Log SQL queries if DEBUG=True
            )
            
            # Test the connection
            with engine.connect() as conn:
                print("✅ Database connection successful!")
                return engine
                
        except OperationalError as e:
            if attempt < max_retries:
                print(f"⚠️ Database connection failed: {e}")
                print(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
            else:
                print(f"❌ Database connection failed after {max_retries} attempts")
                raise


# Create engine with retry logic
engine = create_db_engine_with_retry()


# SessionLocal class for creating database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db(): 
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()