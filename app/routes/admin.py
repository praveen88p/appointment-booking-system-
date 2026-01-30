"""
Admin routes.
Handles admin dashboard, slot management, and appointment approval/rejection.
"""
from fastapi import APIRouter, Request, Form, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from bson import ObjectId
from datetime import datetime, date, time
from typing import Optional

from app.database import get_database
from app.utils.dependencies import require_admin

router = APIRouter(prefix="/admin")
templates = Jinja2Templates(directory="app/templates")


@router.get("/dashboard", response_class=HTMLResponse)
async def admin_dashboard(
    request: Request,
    user: dict = Depends(require_admin)
):
    """
    Admin dashboard with overview statistics.
    """
    db = get_database()
    
    # Get statistics
    total_slots = await db.availability_slots.count_documents({})
    active_slots = await db.availability_slots.count_documents({"is_active": True})
    total_appointments = await db.appointments.count_documents({})
    pending_appointments = await db.appointments.count_documents({"status": "pending"})
    approved_appointments = await db.appointments.count_documents({"status": "approved"})
    
    return templates.TemplateResponse("admin_dashboard.html", {
        "request": request,
        "user": user,
        "stats": {
            "total_slots": total_slots,
            "active_slots": active_slots,
            "total_appointments": total_appointments,
            "pending_appointments": pending_appointments,
            "approved_appointments": approved_appointments
        }
    })


@router.get("/slots", response_class=HTMLResponse)
async def list_slots(
    request: Request,
    user: dict = Depends(require_admin)
):
    """
    List all availability slots with edit/delete options.
    """
    db = get_database()
    
    slots_cursor = db.availability_slots.find({}).sort("date", 1).sort("start_time", 1)
    slots = await slots_cursor.to_list(length=None)
    
    # Format slots for display
    formatted_slots = []
    for slot in slots:
        formatted_slots.append({
            "_id": str(slot["_id"]),
            "date": slot["date"].strftime("%Y-%m-%d"),
            "date_str": slot["date"].strftime("%B %d, %Y"),
            "start_time": slot["start_time"].strftime("%H:%M"),
            "start_time_str": slot["start_time"].strftime("%I:%M %p"),
            "end_time": slot["end_time"].strftime("%H:%M"),
            "end_time_str": slot["end_time"].strftime("%I:%M %p"),
            "is_active": slot["is_active"]
        })
    
    return templates.TemplateResponse("admin_slots.html", {
        "request": request,
        "user": user,
        "slots": formatted_slots,
        "message": request.query_params.get("message"),
        "error": request.query_params.get("error")
    })


@router.get("/slots/new", response_class=HTMLResponse)
async def new_slot_form(
    request: Request,
    user: dict = Depends(require_admin)
):
    """
    Display form to create a new availability slot.
    """
    return templates.TemplateResponse("admin_slot_form.html", {
        "request": request,
        "user": user,
        "slot": None,
        "error": None
    })


@router.post("/slots/new")
async def create_slot(
    request: Request,
    user: dict = Depends(require_admin),
    slot_date: str = Form(...),
    start_time: str = Form(...),
    end_time: str = Form(...),
    is_active: Optional[str] = Form(None)
):
    """
    Create a new availability slot.
    Validates no overlapping slots exist.
    """
    db = get_database()
    
    try:
        # Parse date and times
        parsed_date = datetime.strptime(slot_date, "%Y-%m-%d").date()
        parsed_start = datetime.strptime(start_time, "%H:%M").time()
        parsed_end = datetime.strptime(end_time, "%H:%M").time()
        
        # Validate end time is after start time
        if parsed_end <= parsed_start:
            return templates.TemplateResponse("admin_slot_form.html", {
                "request": request,
                "user": user,
                "slot": None,
                "error": "End time must be after start time"
            }, status_code=status.HTTP_400_BAD_REQUEST)
        
        # Check for overlapping slots
        overlapping = await db.availability_slots.find_one({
            "date": parsed_date,
            "start_time": parsed_start,
            "end_time": parsed_end
        })
        
        if overlapping:
            return templates.TemplateResponse("admin_slot_form.html", {
                "request": request,
                "user": user,
                "slot": None,
                "error": "A slot with this exact date and time already exists"
            }, status_code=status.HTTP_400_BAD_REQUEST)
        
        # Create slot
        slot_data = {
            "date": parsed_date,
            "start_time": parsed_start,
            "end_time": parsed_end,
            "is_active": is_active == "on"
        }
        
        await db.availability_slots.insert_one(slot_data)
        
        return RedirectResponse(
            url="/admin/slots?message=Slot created successfully",
            status_code=status.HTTP_302_FOUND
        )
        
    except ValueError as e:
        return templates.TemplateResponse("admin_slot_form.html", {
            "request": request,
            "user": user,
            "slot": None,
            "error": f"Invalid date or time format: {str(e)}"
        }, status_code=status.HTTP_400_BAD_REQUEST)


@router.get("/slots/{slot_id}/edit", response_class=HTMLResponse)
async def edit_slot_form(
    request: Request,
    slot_id: str,
    user: dict = Depends(require_admin)
):
    """
    Display form to edit an existing slot.
    """
    db = get_database()
    
    if not ObjectId.is_valid(slot_id):
        raise HTTPException(status_code=400, detail="Invalid slot ID")
    
    slot = await db.availability_slots.find_one({"_id": ObjectId(slot_id)})
    
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not found")
    
    # Format slot for form
    formatted_slot = {
        "_id": str(slot["_id"]),
        "date": slot["date"].strftime("%Y-%m-%d"),
        "start_time": slot["start_time"].strftime("%H:%M"),
        "end_time": slot["end_time"].strftime("%H:%M"),
        "is_active": slot["is_active"]
    }
    
    return templates.TemplateResponse("admin_slot_form.html", {
        "request": request,
        "user": user,
        "slot": formatted_slot,
        "error": None
    })


@router.post("/slots/{slot_id}/edit")
async def update_slot(
    request: Request,
    slot_id: str,
    user: dict = Depends(require_admin),
    slot_date: str = Form(...),
    start_time: str = Form(...),
    end_time: str = Form(...),
    is_active: Optional[str] = Form(None)
):
    """
    Update an existing slot.
    """
    db = get_database()
    
    if not ObjectId.is_valid(slot_id):
        raise HTTPException(status_code=400, detail="Invalid slot ID")
    
    try:
        # Parse date and times
        parsed_date = datetime.strptime(slot_date, "%Y-%m-%d").date()
        parsed_start = datetime.strptime(start_time, "%H:%M").time()
        parsed_end = datetime.strptime(end_time, "%H:%M").time()
        
        # Validate end time is after start time
        if parsed_end <= parsed_start:
            slot = await db.availability_slots.find_one({"_id": ObjectId(slot_id)})
            formatted_slot = {
                "_id": slot_id,
                "date": slot_date,
                "start_time": start_time,
                "end_time": end_time,
                "is_active": is_active == "on"
            }
            return templates.TemplateResponse("admin_slot_form.html", {
                "request": request,
                "user": user,
                "slot": formatted_slot,
                "error": "End time must be after start time"
            }, status_code=status.HTTP_400_BAD_REQUEST)
        
        # Update slot
        update_data = {
            "date": parsed_date,
            "start_time": parsed_start,
            "end_time": parsed_end,
            "is_active": is_active == "on"
        }
        
        await db.availability_slots.update_one(
            {"_id": ObjectId(slot_id)},
            {"$set": update_data}
        )
        
        return RedirectResponse(
            url="/admin/slots?message=Slot updated successfully",
            status_code=status.HTTP_302_FOUND
        )
        
    except ValueError as e:
        slot = await db.availability_slots.find_one({"_id": ObjectId(slot_id)})
        formatted_slot = {
            "_id": slot_id,
            "date": slot_date,
            "start_time": start_time,
            "end_time": end_time,
            "is_active": is_active == "on"
        }
        return templates.TemplateResponse("admin_slot_form.html", {
            "request": request,
            "user": user,
            "slot": formatted_slot,
            "error": f"Invalid date or time format: {str(e)}"
        }, status_code=status.HTTP_400_BAD_REQUEST)


@router.post("/slots/{slot_id}/delete")
async def delete_slot(
    request: Request,
    slot_id: str,
    user: dict = Depends(require_admin)
):
    """
    Delete a slot. Only allowed if no approved appointments exist.
    """
    db = get_database()
    
    if not ObjectId.is_valid(slot_id):
        raise HTTPException(status_code=400, detail="Invalid slot ID")
    
    slot_object_id = ObjectId(slot_id)
    
    # Check if slot has any approved appointments
    approved_appointment = await db.appointments.find_one({
        "slot_id": slot_object_id,
        "status": "approved"
    })
    
    if approved_appointment:
        return RedirectResponse(
            url="/admin/slots?error=Cannot delete slot with approved appointments",
            status_code=status.HTTP_302_FOUND
        )
    
    # Delete the slot
    await db.availability_slots.delete_one({"_id": slot_object_id})
    
    # Also delete any pending/rejected appointments for this slot
    await db.appointments.delete_many({"slot_id": slot_object_id})
    
    return RedirectResponse(
        url="/admin/slots?message=Slot deleted successfully",
        status_code=status.HTTP_302_FOUND
    )


@router.get("/appointments", response_class=HTMLResponse)
async def list_appointments(
    request: Request,
    user: dict = Depends(require_admin)
):
    """
    List all appointments with user and slot details.
    """
    db = get_database()
    
    appointments_cursor = db.appointments.find({}).sort("created_at", -1)
    appointments = await appointments_cursor.to_list(length=None)
    
    # Enrich appointments with user and slot details
    enriched_appointments = []
    for appointment in appointments:
        user_doc = await db.users.find_one({"_id": appointment["user_id"]})
        slot = await db.availability_slots.find_one({"_id": appointment["slot_id"]})
        
        if user_doc and slot:
            enriched_appointments.append({
                "_id": str(appointment["_id"]),
                "user_name": user_doc["name"],
                "user_email": user_doc["email"],
                "status": appointment["status"],
                "created_at": appointment["created_at"].strftime("%B %d, %Y at %I:%M %p"),
                "date": slot["date"].strftime("%B %d, %Y"),
                "start_time": slot["start_time"].strftime("%I:%M %p"),
                "end_time": slot["end_time"].strftime("%I:%M %p")
            })
    
    return templates.TemplateResponse("admin_appointments.html", {
        "request": request,
        "user": user,
        "appointments": enriched_appointments,
        "message": request.query_params.get("message"),
        "error": request.query_params.get("error")
    })


@router.post("/appointments/{appointment_id}/approve")
async def approve_appointment(
    request: Request,
    appointment_id: str,
    user: dict = Depends(require_admin)
):
    """
    Approve an appointment.
    Prevents approval if slot already has an approved appointment.
    """
    db = get_database()
    
    if not ObjectId.is_valid(appointment_id):
        raise HTTPException(status_code=400, detail="Invalid appointment ID")
    
    appointment_object_id = ObjectId(appointment_id)
    
    # Get the appointment
    appointment = await db.appointments.find_one({"_id": appointment_object_id})
    
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Check if slot already has an approved appointment
    existing_approved = await db.appointments.find_one({
        "slot_id": appointment["slot_id"],
        "status": "approved",
        "_id": {"$ne": appointment_object_id}  # Exclude current appointment
    })
    
    if existing_approved:
        return RedirectResponse(
            url="/admin/appointments?error=This slot already has an approved appointment",
            status_code=status.HTTP_302_FOUND
        )
    
    # Approve the appointment
    await db.appointments.update_one(
        {"_id": appointment_object_id},
        {"$set": {"status": "approved"}}
    )
    
    return RedirectResponse(
        url="/admin/appointments?message=Appointment approved successfully",
        status_code=status.HTTP_302_FOUND
    )


@router.post("/appointments/{appointment_id}/reject")
async def reject_appointment(
    request: Request,
    appointment_id: str,
    user: dict = Depends(require_admin)
):
    """
    Reject an appointment.
    """
    db = get_database()
    
    if not ObjectId.is_valid(appointment_id):
        raise HTTPException(status_code=400, detail="Invalid appointment ID")
    
    # Reject the appointment
    result = await db.appointments.update_one(
        {"_id": ObjectId(appointment_id)},
        {"$set": {"status": "rejected"}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    return RedirectResponse(
        url="/admin/appointments?message=Appointment rejected",
        status_code=status.HTTP_302_FOUND
    )
