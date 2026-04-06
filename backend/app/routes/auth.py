from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database import get_async_session
from app.models import User, Session as UserSession
from app.services.auth_service import get_password_hash, verify_password, create_access_token
from app.middleware.auth_middleware import get_current_user
from pydantic import BaseModel
from typing import Any

router = APIRouter()

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

@router.post("/register")
async def register_user(request: RegisterRequest, db: AsyncSession = Depends(get_async_session)) -> Any:
    # Check if user exists
    existing = await db.execute(select(User).where(User.email == request.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")
        
    hashed_password = get_password_hash(request.password)
    
    new_user = User(
        username=request.username,
        email=request.email,
        password_hash=hashed_password,
        role="user"
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    # Generate token
    token = create_access_token(data={"sub": str(new_user.id)})
    
    # Log session as requested by ER Diagram
    session_log = UserSession(
        user_id=new_user.id,
        token=token,
        ip_address="127.0.0.1" # Mock client IP
    )
    db.add(session_log)
    await db.commit()
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": new_user.id,
        "username": new_user.username,
        "email": new_user.email
    }

@router.post("/login")
async def login_user(request: LoginRequest, db: AsyncSession = Depends(get_async_session)) -> Any:
    user_res = await db.execute(select(User).where(User.email == request.email))
    user = user_res.scalar_one_or_none()
    
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
        
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated")
        
    token = create_access_token(data={"sub": str(user.id)})
    
    # Log session
    session_log = UserSession(
        user_id=user.id,
        token=token,
        ip_address="127.0.0.1" 
    )
    db.add(session_log)
    await db.commit()

    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user.id,
        "username": user.username,
        "email": user.email
    }

@router.get("/me")
async def get_my_profile(current_user: User = Depends(get_current_user)) -> Any:
    return {
        "user_id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "role": current_user.role,
        "is_active": current_user.is_active,
        "created_at": current_user.created_at
    }
