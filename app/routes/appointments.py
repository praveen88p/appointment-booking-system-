"""
User appointment routes.
Handles viewing available slots, booking appointments, and viewing user's appointments.
"""
from fastapi import APIRouter, Request, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from bson import ObjectId
from datetime import datetime

from app.database import get_database
from app.utils.dependencies import require_auth

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/slots", response_class=HTMLResponse)
async def view_available_slots(
    request: Request,
    user: dict = Depends(require_auth)
):
    """
    Display available time slots for booking.
    Shows only active slots that don't have an approved appointment.
    """
    db = get_database()
    
    # Get all active slots
    slots_cursor = db.availability_slots.find({"is_active": True}).sort("date", 1).sort("start_time", 1)
    all_slots = await slots_cursor.to_list(length=None)
    
    # Filter out slots that already have approved appointments
    available_slots = []
    for slot in all_slots:
        # Check if slot has an approved appointment
        approved_appointment = await db.appointments.find_one({
            "slot_id": slot["_id"],
            "status": "approved"
        })
        
        if not approved_appointment:
            # Format slot for display
            slot["_id"] = str(slot["_id"])
            slot["date_str"] = slot["date"].strftime("%B %d, %Y")
            slot["start_time_str"] = slot["start_time"].strftime("%I:%M %p")
            slot["end_time_str"] = slot["end_time"].strftime("%I:%M %p")
            available_slots.append(slot)
    
    return templates.TemplateResponse("available_slots.html", {
        "request": request,
        "user": user,
        "slots": available_slots,
        "message": request.query_params.get("message")
    })


@router.post("/book/{slot_id}")
async def book_appointment(
    request: Request,
    slot_id: str,
    user: dict = Depends(require_auth)
):
    """
    Book an appointment for a specific slot.
    Creates appointment with 'pending' status.
    Prevents booking if slot already has an approved appointment.
    """
    db = get_database()
    
    # Validate slot_id format
    if not ObjectId.is_valid(slot_id):
        raise HTTPException(status_code=400, detail="Invalid slot ID")
    
    slot_object_id = ObjectId(slot_id)
    
    # Check if slot exists and is active
    slot = await db.availability_slots.find_one({
        "_id": slot_object_id,
        "is_active": True
    })
    
    if not slot:
        return RedirectResponse(
            url="/slots?message=Slot not found or not available",
            status_code=status.HTTP_302_FOUND
        )
    
    # Check if slot already has an approved appointment
    existing_approved = await db.appointments.find_one({
        "slot_id": slot_object_id,
        "status": "approved"
    })
    
    if existing_approved:
        return RedirectResponse(
            url="/slots?message=This slot is already booked",
            status_code=status.HTTP_302_FOUND
        )
    
    # Check if user already has a pending or approved appointment for this slot
    user_existing = await db.appointments.find_one({
        "slot_id": slot_object_id,
        "user_id": ObjectId(user["user_id"]),
        "status": {"$in": ["pending", "approved"]}
    })
    
    if user_existing:
        return RedirectResponse(
            url="/slots?message=You already have a booking for this slot",
            status_code=status.HTTP_302_FOUND
        )
    
    # Create appointment
    appointment_data = {
        "user_id": ObjectId(user["user_id"]),
        "slot_id": slot_object_id,
        "status": "pending",
        "created_at": datetime.utcnow()
    }
    
    await db.appointments.insert_one(appointment_data)
    
    return RedirectResponse(
        url="/my-appointments?message=Appointment booked successfully! Waiting for admin approval.",
        status_code=status.HTTP_302_FOUND
    )


@router.get("/my-appointments", response_class=HTMLResponse)
async def view_my_appointments(
    request: Request,
    user: dict = Depends(require_auth)
):
    """
    Display user's appointments with their status.
    """
    db = get_database()
    
    # Get user's appointments
    appointments_cursor = db.appointments.find({
        "user_id": ObjectId(user["user_id"])
    }).sort("created_at", -1)
    
    appointments = await appointments_cursor.to_list(length=None)
    
    # Enrich appointments with slot details
    enriched_appointments = []
    for appointment in appointments:
        slot = await db.availability_slots.find_one({"_id": appointment["slot_id"]})
        
        if slot:
            enriched_appointments.append({
                "_id": str(appointment["_id"]),
                "status": appointment["status"],
                "created_at": appointment["created_at"].strftime("%B %d, %Y at %I:%M %p"),
                "date": slot["date"].strftime("%B %d, %Y"),
                "start_time": slot["start_time"].strftime("%I:%M %p"),
                "end_time": slot["end_time"].strftime("%I:%M %p")
            })
    
    return templates.TemplateResponse("user_appointments.html", {
        "request": request,
        "user": user,
        "appointments": enriched_appointments,
        "message": request.query_params.get("message")
    })
