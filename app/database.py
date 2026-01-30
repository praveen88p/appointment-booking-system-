"""
MongoDB database connection and setup.
Handles async connection using Motor and creates necessary indexes.
"""
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, IndexModel
from app.config import settings

# Global MongoDB client and database instances
client: AsyncIOMotorClient = None
db: AsyncIOMotorDatabase = None


async def connect_to_mongo():
    """
    Establish connection to MongoDB and create indexes.
    Called on application startup.
    """
    global client, db
    
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DATABASE_NAME]
    
    # Create indexes for data integrity and performance
    await create_indexes()
    
    print(f"✅ Connected to MongoDB: {settings.DATABASE_NAME}")


async def close_mongo_connection():
    """
    Close MongoDB connection.
    Called on application shutdown.
    """
    global client
    
    if client:
        client.close()
        print("❌ Closed MongoDB connection")


async def create_indexes():
    """
    Create MongoDB indexes for enforcing constraints and improving performance.
    """
    # Users collection: unique email index
    await db.users.create_index(
        [("email", ASCENDING)],
        unique=True,
        name="unique_email"
    )
    
    # Availability slots: compound unique index to prevent overlapping slots
    await db.availability_slots.create_index(
        [("date", ASCENDING), ("start_time", ASCENDING), ("end_time", ASCENDING)],
        unique=True,
        name="unique_slot_time"
    )
    
    # Appointments: partial unique index on slot_id where status is "approved"
    # This prevents double booking - only one approved appointment per slot
    await db.appointments.create_index(
        [("slot_id", ASCENDING)],
        unique=True,
        partialFilterExpression={"status": "approved"},
        name="unique_approved_slot"
    )
    
    # Additional indexes for query performance
    await db.appointments.create_index([("user_id", ASCENDING)])
    await db.appointments.create_index([("status", ASCENDING)])
    
    print("✅ Created MongoDB indexes")


def get_database() -> AsyncIOMotorDatabase:
    """
    Dependency function to get database instance.
    Used in FastAPI route dependencies.
    """
    return db
