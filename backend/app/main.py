"""
Main FastAPI application entry point.
Follows clean architecture principles with proper dependency injection.
"""

import logging.config
import os
from contextlib import asynccontextmanager

from app.core.dependency_injection import get_container
from app.database import close_mongo_connection, connect_to_mongo
from app.routers import applications, reminders
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Load environment variables
load_dotenv()

# Configure logging
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "[%(asctime)s] %(levelname)s in %(name)s: %(message)s",
        }
    },
    "handlers": {
        "default": {
            "formatter": "default",
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
        }
    },
    "root": {"level": "INFO", "handlers": ["default"]},
    "loggers": {"app": {"level": "INFO", "handlers": ["default"], "propagate": False}},
}

logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger("app.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown procedures.
    """
    # Startup
    logger.info("Starting Job Application Tracker API")

    try:
        # Initialize dependency injection container
        container = get_container()
        logger.info("Dependency injection container initialized")

        # Connect to MongoDB
        await connect_to_mongo()
        logger.info("Database connection established")

    except Exception as e:
        logger.error(f"Failed to start application: {str(e)}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down Job Application Tracker API")

    try:
        # Close database connections
        await close_mongo_connection()
        logger.info("Database connections closed")

        # Close any service connections if needed
        # temporal_service = container.get(IWorkflowService)
        # if hasattr(temporal_service, 'close'):
        #     await temporal_service.close()

    except Exception as e:
        logger.error(f"Error during shutdown: {str(e)}")


app = FastAPI(
    title="Job Application Tracker API",
    description="API for tracking job applications with Temporal.io workflows and MongoDB",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001", 
        "http://frontend:3000",
        "http://13.201.95.214",
        "http://13.201.95.214:3000",
        "http://13.201.95.214:80",
        "*"  # Allow all origins for now
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["*"],
)

# Include routers
app.include_router(applications.router, prefix="/api/v1")
app.include_router(reminders.router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "message": "Job Application Tracker API",
        "version": "1.0.0",
        "database": "MongoDB",
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "database": "MongoDB"}

@app.get("/api/v1/health")
async def api_health_check():
    return {"status": "healthy", "api": "v1", "database": "MongoDB"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
