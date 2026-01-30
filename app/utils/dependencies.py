"""
FastAPI dependencies for authentication and authorization.
Provides dependency functions to protect routes and enforce role-based access.
"""
from typing import Optional
from fastapi import Request, HTTPException, status
from bson import ObjectId


async def get_current_user(request: Request) -> Optional[dict]:
    """
    Get the current authenticated user from session.
    
    Args:
        request: FastAPI request object
        
    Returns:
        User data dict with 'user_id' and 'role', or None if not authenticated
    """
    user_id = request.session.get("user_id")
    role = request.session.get("role")
    
    if not user_id or not role:
        return None
    
    return {
        "user_id": user_id,
        "role": role
    }


async def require_auth(request: Request) -> dict:
    """
    Require authentication. Raises 401 if user is not logged in.
    
    Args:
        request: FastAPI request object
        
    Returns:
        User data dict
        
    Raises:
        HTTPException: 401 if not authenticated
    """
    user = await get_current_user(request)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    return user


async def require_admin(request: Request) -> dict:
    """
    Require admin role. Raises 403 if user is not an admin.
    
    Args:
        request: FastAPI request object
        
    Returns:
        User data dict
        
    Raises:
        HTTPException: 401 if not authenticated, 403 if not admin
    """
    user = await require_auth(request)
    if user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return user


async def require_user_role(request: Request) -> dict:
    """
    Require user role (not admin). Raises 403 if user is an admin.
    
    Args:
        request: FastAPI request object
        
    Returns:
        User data dict
        
    Raises:
        HTTPException: 401 if not authenticated, 403 if not a regular user
    """
    user = await require_auth(request)
    if user["role"] != "user":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User access required"
        )
    return user
