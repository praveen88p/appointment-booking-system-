"""
User model for MongoDB.
Represents users with authentication and role-based access.
"""
from typing import Literal, Optional
from pydantic import BaseModel, Field, EmailStr
from bson import ObjectId


class PyObjectId(ObjectId):
    """Custom ObjectId type for Pydantic validation"""
    
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)
    
    @classmethod
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")


class User(BaseModel):
    """
    User document model.
    
    Fields:
        id: MongoDB ObjectId (mapped from _id)
        name: User's full name
        email: Unique email address
        password_hash: Bcrypt hashed password
        role: User role - either "user" or "admin"
    """
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    password_hash: str
    role: Literal["user", "admin"] = "user"
    
    class Config:
        # Allow arbitrary types like ObjectId
        arbitrary_types_allowed = True
        # Use _id as the field name in MongoDB
        populate_by_name = True
        json_encoders = {ObjectId: str}
        json_schema_extra = {
            "example": {
                "name": "John Doe",
                "email": "john@example.com",
                "password_hash": "$2b$12$...",
                "role": "user"
            }
        }
