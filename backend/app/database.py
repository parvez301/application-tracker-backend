import os
import asyncio
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from dotenv import load_dotenv

from app.models.job_application import JobApplication

load_dotenv()

class Database:
    client: Optional[AsyncIOMotorClient] = None
    database = None

db = Database()

def get_database_url() -> str:
    """Get MongoDB connection URL from environment variables."""
    mongodb_url = os.getenv("MONGODB_URL")
    if mongodb_url:
        return mongodb_url
    
    # Build URL from components
    mongodb_host = os.getenv("MONGODB_HOST", "localhost")
    mongodb_port = os.getenv("MONGODB_PORT", "27017")
    mongodb_username = os.getenv("MONGODB_USERNAME")
    mongodb_password = os.getenv("MONGODB_PASSWORD")
    mongodb_database = os.getenv("MONGODB_DATABASE", "jobtracker")
    
    if mongodb_username and mongodb_password:
        return f"mongodb://{mongodb_username}:{mongodb_password}@{mongodb_host}:{mongodb_port}/{mongodb_database}"
    else:
        return f"mongodb://{mongodb_host}:{mongodb_port}/{mongodb_database}"

async def connect_to_mongo():
    """Create database connection and initialize beanie."""
    database_url = get_database_url()
    db.client = AsyncIOMotorClient(database_url)
    
    # Get database name from URL or environment
    database_name = os.getenv("MONGODB_DATABASE", "jobtracker")
    db.database = db.client[database_name]
    
    # Initialize beanie with the models
    await init_beanie(database=db.database, document_models=[JobApplication])

async def close_mongo_connection():
    """Close database connection."""
    if db.client:
        db.client.close()

def get_database():
    """Get database instance."""
    return db.database

async def get_mongo_client():
    """Get MongoDB client instance."""
    if not db.client:
        await connect_to_mongo()
    return db.client