"""
Appointment model for MongoDB.
Represents user bookings for availability slots with approval workflow.
"""
from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field
from bson import ObjectId
from app.models.user import PyObjectId


class Appointment(BaseModel):
    """
    Appointment document model.
    
    Fields:
        id: MongoDB ObjectId (mapped from _id)
        user_id: Reference to User document
        slot_id: Reference to AvailabilitySlot document
        status: Appointment status - "pending", "approved", or "rejected"
        created_at: Timestamp when appointment was created
    
    Note:
        MongoDB has a partial unique index on slot_id where status="approved"
        to prevent double booking of the same slot.
    """
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    user_id: PyObjectId
    slot_id: PyObjectId
    status: Literal["pending", "approved", "rejected"] = "pending"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        arbitrary_types_allowed = True
        populate_by_name = True
        json_encoders = {
            ObjectId: str,
            datetime: lambda v: v.isoformat()
        }
        json_schema_extra = {
            "example": {
                "user_id": "507f1f77bcf86cd799439011",
                "slot_id": "507f1f77bcf86cd799439012",
                "status": "pending",
                "created_at": "2026-01-31T01:00:00"
            }
        }
