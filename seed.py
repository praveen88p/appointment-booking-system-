"""
Seed script to populate the database with initial data.
Creates an admin user and sample availability slots.
"""
import asyncio
from datetime import date, time, timedelta, datetime
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings
from app.utils.auth import hash_password


async def seed_database():
    """Seed the database with initial data"""
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DATABASE_NAME]
    
    print("🌱 Seeding database...")
    
    # Create admin user
    admin_email = "admin@example.com"
    existing_admin = await db.users.find_one({"email": admin_email})
    
    if not existing_admin:
        admin_data = {
            "name": "Admin User",
            "email": admin_email,
            "password_hash": hash_password("admin123"),
            "role": "admin"
        }
        await db.users.insert_one(admin_data)
        print(f"✅ Created admin user: {admin_email} / admin123")
    else:
        print(f"ℹ️  Admin user already exists: {admin_email}")
    
    # Create sample regular user
    user_email = "user@example.com"
    existing_user = await db.users.find_one({"email": user_email})
    
    if not existing_user:
        user_data = {
            "name": "Test User",
            "email": user_email,
            "password_hash": hash_password("user123"),
            "role": "user"
        }
        await db.users.insert_one(user_data)
        print(f"✅ Created test user: {user_email} / user123")
    else:
        print(f"ℹ️  Test user already exists: {user_email}")
    
    # Create sample availability slots
    today = date.today()
    slots_created = 0
    
    # Create slots for the next 7 days
    for day_offset in range(1, 8):
        slot_date = today + timedelta(days=day_offset)
        
        # Convert date and time to datetime for MongoDB compatibility
        # Morning slot: 9:00 AM - 10:00 AM
        morning_slot = {
            "date": datetime.combine(slot_date, time(0, 0)),  # Store as datetime
            "start_time": datetime.combine(slot_date, time(9, 0)),
            "end_time": datetime.combine(slot_date, time(10, 0)),
            "is_active": True
        }
        
        # Afternoon slot: 2:00 PM - 3:00 PM
        afternoon_slot = {
            "date": datetime.combine(slot_date, time(0, 0)),
            "start_time": datetime.combine(slot_date, time(14, 0)),
            "end_time": datetime.combine(slot_date, time(15, 0)),
            "is_active": True
        }
        
        # Evening slot: 5:00 PM - 6:00 PM
        evening_slot = {
            "date": datetime.combine(slot_date, time(0, 0)),
            "start_time": datetime.combine(slot_date, time(17, 0)),
            "end_time": datetime.combine(slot_date, time(18, 0)),
            "is_active": True
        }
        
        # Check if slots already exist
        for slot in [morning_slot, afternoon_slot, evening_slot]:
            existing = await db.availability_slots.find_one({
                "date": slot["date"],
                "start_time": slot["start_time"],
                "end_time": slot["end_time"]
            })
            
            if not existing:
                await db.availability_slots.insert_one(slot)
                slots_created += 1
    
    if slots_created > 0:
        print(f"✅ Created {slots_created} availability slots")
    else:
        print("ℹ️  Sample slots already exist")
    
    # Close connection
    client.close()
    print("✨ Database seeding complete!")
    print("\n📝 Login Credentials:")
    print("   Admin: admin@example.com / admin123")
    print("   User:  user@example.com / user123")


if __name__ == "__main__":
    asyncio.run(seed_database())
