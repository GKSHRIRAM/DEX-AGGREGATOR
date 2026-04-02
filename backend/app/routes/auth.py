from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_async_session
from app.repositories.user_repo import UserRepository
from app.models.user import User, UserRole
from app.services.auth_service import hash_password, verify_password, create_access_token
import structlog

router = APIRouter(prefix="/auth", tags=["Auth"])
logger = structlog.get_logger(__name__)


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    role: UserRole = UserRole.user


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str
    role: str


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(req: RegisterRequest, session: AsyncSession = Depends(get_async_session)):
    """Create a new user account and return a JWT token."""
    repo = UserRepository(session)

    if await repo.email_exists(req.email):
        raise HTTPException(status_code=400, detail="Email already registered")

    if len(req.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")

    user = User(
        email=req.email.lower(),
        password_hash=hash_password(req.password),
        role=req.role,
    )
    user = await repo.create(user)
    token = create_access_token(user.id, user.email, user.role.value)

    logger.info("user_registered", user_id=user.id, email=user.email)
    return TokenResponse(
        access_token=token, user_id=user.id,
        email=user.email, role=user.role.value
    )


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, session: AsyncSession = Depends(get_async_session)):
    """Authenticate and return a JWT token."""
    repo = UserRepository(session)
    user = await repo.get_by_email(req.email.lower())

    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    token = create_access_token(user.id, user.email, user.role.value)
    logger.info("user_login", user_id=user.id)
    return TokenResponse(
        access_token=token, user_id=user.id,
        email=user.email, role=user.role.value
    )


@router.get("/me")
async def me(session: AsyncSession = Depends(get_async_session),
             current_user: User = Depends(__import__('app.middleware.auth_middleware',
                                                      fromlist=['get_current_user']).get_current_user)):
    return {"id": current_user.id, "email": current_user.email, "role": current_user.role.value}
