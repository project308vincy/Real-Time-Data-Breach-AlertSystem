"""
FastAPI Application Factory
Main entry point for the breach alert system backend
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import os

from db import Database
from scanner import router as scanner_router
from password_checker import password_checker

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup
    logger.info("Starting up Breach Alert System...")
    await Database.create_pool()
    logger.info("Database pool created successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Breach Alert System...")
    await Database.close_pool()
    logger.info("Database pool closed")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application"""
    app = FastAPI(
        title="Real-Time Data Breach Alert System",
        description="API for monitoring data breaches and alerting users in the Legal & Government Ecosystem",
        version="1.0.0",
        lifespan=lifespan
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, specify exact origins
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routers
    app.include_router(scanner_router)
    
    # Health check endpoint
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "service": "breach-alert-system"}
    
    # Root endpoint
    @app.get("/")
    async def root():
        return {
            "message": "Real-Time Data Breach Alert System API",
            "version": "1.0.0",
            "endpoints": {
                "health": "/health",
                "register": "/api/register",
                "dashboard": "/api/dashboard",
                "check_breach": "/api/check-breach",
                "resolve_alert": "/api/resolve-alert",
                "check_password": "/api/check-password"
            }
        }
    
    # Password checker endpoint
    @app.post("/api/check-password")
    async def check_password(password: str):
        """Check if a password has been exposed in breaches"""
        try:
            count = password_checker.check_password_pwned(password)
            advice = password_checker.get_password_strength_advice(count)
            
            return {
                "pwned": count > 0,
                "count": count,
                "message": advice["message"],
                "strength": advice["strength"],
                "action": advice["action"]
            }
        except Exception as e:
            logger.error(f"Error checking password: {e}")
            return {
                "pwned": False,
                "count": 0,
                "message": "Unable to check password at this time",
                "strength": "Unknown",
                "action": "Try again later"
            }
    
    return app


# Create app instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=True
    )
