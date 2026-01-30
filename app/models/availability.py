"""
Availability Slot model for MongoDB.
Represents time slots that can be booked for appointments.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, validator
from bson import ObjectId
from app.models.user import PyObjectId


class AvailabilitySlot(BaseModel):
    """
    Availability slot document model.
    
    Fields:
        id: MongoDB ObjectId (mapped from _id)
        date: Date of the slot (stored as datetime with time at 00:00)
        start_time: Start datetime of the slot
        end_time: End datetime of the slot
        is_active: Whether the slot is available for booking
    """
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    date: datetime  # Stored as datetime for MongoDB compatibility
    start_time: datetime
    end_time: datetime
    is_active: bool = True
    
    @validator("end_time")
    def validate_end_time(cls, v, values):
        """Ensure end_time is after start_time"""
        if "start_time" in values and v <= values["start_time"]:
            raise ValueError("end_time must be after start_time")
        return v
    
    class Config:
        arbitrary_types_allowed = True
        populate_by_name = True
        json_encoders = {
            ObjectId: str,
            datetime: lambda v: v.isoformat()
        }
        json_schema_extra = {
            "example": {
                "date": "2026-02-15T00:00:00",
                "start_time": "2026-02-15T09:00:00",
                "end_time": "2026-02-15T10:00:00",
                "is_active": True
            }
        }
