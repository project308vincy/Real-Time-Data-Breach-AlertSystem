"""
Demo version of main.py using SQLite (no PostgreSQL/Redis required)
Simplified for local demonstration without Docker
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from db_sqlite import DatabaseSQLite
from scanner_demo import router as scanner_router
from password_checker import password_checker

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup
    logger.info("Starting up Breach Alert System (Demo Mode with SQLite)...")
    DatabaseSQLite.get_connection()
    logger.info("SQLite database initialized successfully")
    
    yield
        
    # Shutdown
    logger.info("Shutting down Breach Alert System...")
    DatabaseSQLite.close()
    logger.info("Database connection closed")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application"""
    app = FastAPI(
        title="Real-Time Data Breach Alert System (Demo)",
        description="API for monitoring data breaches and alerting users in the Legal & Government Ecosystem (Demo Mode with SQLite)",
        version="1.0.0-demo",
        lifespan=lifespan
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routers
    app.include_router(scanner_router)
    
    # Health check endpoint
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "service": "breach-alert-system-demo", "database": "sqlite"}
    
    # Root endpoint
    @app.get("/")
    async def root():
        return {
            "message": "Real-Time Data Breach Alert System API (Demo Mode)",
            "version": "1.0.0-demo",
            "database": "SQLite",
            "endpoints": {
                "health": "/health",
                "register": "/api/register",
                "dashboard": "/api/dashboard",
                "check_breach": "/api/check-breach",
                "resolve_alert": "/api/resolve-alert",
                "check_password": "/api/check-password",
                "scan_all": "/api/scan-all"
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
        "main_demo:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
