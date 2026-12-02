from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .users.router import router as users_router
from .stores.router import router as stores_router
from .services.router import router as services_router
from .working_hours.router import router as working_hour_router
from src.bookings.router import router as bookings_router


# Create FastAPI application instance
app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG
)

# CORS middleware - allows Flutter app to call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users_router,
                   prefix="/api/v1/users",
                   tags=["Users"])

app.include_router(stores_router,
                   prefix="/api/v1/stores",
                   tags=["Stores"])

app.include_router(services_router,
                   prefix="/api/v1/stores/{store_id}/services",
                   tags=["Services"])

app.include_router(working_hour_router,
                   prefix="/api/v1/stores/{store_id}/working_hours",
                   tags=["Working_hours"])

app.include_router(bookings_router,
                   prefix="/api/v1/bookings", tags=["bookings"])

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/")
async def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "docs": "/docs",
        "health": "/health"
    }
