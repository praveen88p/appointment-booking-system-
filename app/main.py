"""
FastAPI Application Entry Point.
Configures the application, middleware, templates, and routes.
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.database import connect_to_mongo, close_mongo_connection
from app.routes import auth, appointments, admin

# Create FastAPI application
app = FastAPI(
    title="Appointment Booking System",
    description="A full-stack appointment booking system with admin approval workflow",
    version="1.0.0"
)

# Add session middleware for authentication
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    session_cookie="session",
    max_age=86400  # 24 hours
)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Include routers
app.include_router(auth.router, tags=["Authentication"])
app.include_router(appointments.router, tags=["Appointments"])
app.include_router(admin.router, tags=["Admin"])


@app.on_event("startup")
async def startup_event():
    """
    Application startup event.
    Connects to MongoDB and creates indexes.
    """
    await connect_to_mongo()
    print("🚀 Application started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Application shutdown event.
    Closes MongoDB connection.
    """
    await close_mongo_connection()
    print("👋 Application shutdown complete")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
