"""
Authentication routes.
Handles user registration, login, and logout.
"""
from fastapi import APIRouter, Request, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from bson import ObjectId

from app.database import get_database
from app.utils.auth import hash_password, verify_password
from app.utils.dependencies import get_current_user

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    Home page - redirects based on user role.
    Redirects to admin dashboard if admin, user slots if user, or login if not authenticated.
    """
    user = await get_current_user(request)
    
    if not user:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
    
    if user["role"] == "admin":
        return RedirectResponse(url="/admin/dashboard", status_code=status.HTTP_302_FOUND)
    else:
        return RedirectResponse(url="/slots", status_code=status.HTTP_302_FOUND)


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Display login form"""
    user = await get_current_user(request)
    
    # Redirect if already logged in
    if user:
        return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    
    return templates.TemplateResponse("login.html", {
        "request": request,
        "error": None
    })


@router.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):
    """
    Process login form.
    Validates credentials and creates session.
    """
    db = get_database()
    
    # Find user by email
    user = await db.users.find_one({"email": email})
    
    if not user or not verify_password(password, user["password_hash"]):
        return templates.TemplateResponse("login.html", {
            "request": request,
            "error": "Invalid email or password"
        }, status_code=status.HTTP_400_BAD_REQUEST)
    
    # Create session
    request.session["user_id"] = str(user["_id"])
    request.session["role"] = user["role"]
    request.session["name"] = user["name"]
    
    # Redirect based on role
    if user["role"] == "admin":
        return RedirectResponse(url="/admin/dashboard", status_code=status.HTTP_302_FOUND)
    else:
        return RedirectResponse(url="/slots", status_code=status.HTTP_302_FOUND)


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    """Display registration form"""
    user = await get_current_user(request)
    
    # Redirect if already logged in
    if user:
        return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    
    return templates.TemplateResponse("register.html", {
        "request": request,
        "error": None
    })


@router.post("/register")
async def register(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...)
):
    """
    Process registration form.
    Creates new user account with 'user' role.
    """
    db = get_database()
    
    # Validate passwords match
    if password != confirm_password:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Passwords do not match"
        }, status_code=status.HTTP_400_BAD_REQUEST)
    
    # Validate password length
    if len(password) < 6:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Password must be at least 6 characters"
        }, status_code=status.HTTP_400_BAD_REQUEST)
    
    # Check if email already exists
    existing_user = await db.users.find_one({"email": email})
    if existing_user:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Email already registered"
        }, status_code=status.HTTP_400_BAD_REQUEST)
    
    # Create new user
    user_data = {
        "name": name,
        "email": email,
        "password_hash": hash_password(password),
        "role": "user"  # All registrations are regular users
    }
    
    result = await db.users.insert_one(user_data)
    
    # Auto-login after registration
    request.session["user_id"] = str(result.inserted_id)
    request.session["role"] = "user"
    request.session["name"] = name
    
    return RedirectResponse(url="/slots", status_code=status.HTTP_302_FOUND)


@router.post("/logout")
async def logout(request: Request):
    """
    Logout user by clearing session.
    """
    request.session.clear()
    return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
