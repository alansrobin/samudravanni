"""
Auth router — registration, login, and profile endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.fisherman import Fisherman
from app.services.auth_service import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


# ── Request / Response Schemas ────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    name: str
    phone: str
    password: str
    home_port: str = "Thiruvananthapuram"
    boat_type: str = "Vallam"
    language: str = "ml"


class LoginRequest(BaseModel):
    phone: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


class UserResponse(BaseModel):
    id: int
    name: str
    phone: str
    home_port: str
    boat_type: str
    language: str


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """Register a new fisherman account."""
    # Check for existing phone
    existing = await db.execute(select(Fisherman).where(Fisherman.phone == req.phone))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Phone number already registered")

    user = Fisherman(
        name=req.name,
        phone=req.phone,
        hashed_password=hash_password(req.password),
        home_port=req.home_port,
        boat_type=req.boat_type,
        language=req.language,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    token = create_access_token({"sub": str(user.id)})

    return TokenResponse(
        access_token=token,
        user=_user_dict(user),
    )


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Login with phone + password → JWT token."""
    result = await db.execute(select(Fisherman).where(Fisherman.phone == req.phone))
    user = result.scalar_one_or_none()

    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid phone or password")

    token = create_access_token({"sub": str(user.id)})

    return TokenResponse(
        access_token=token,
        user=_user_dict(user),
    )


@router.get("/me", response_model=UserResponse)
async def get_profile(user: Fisherman = Depends(get_current_user)):
    """Get current user profile."""
    return UserResponse(**_user_dict(user))


def _user_dict(user: Fisherman) -> dict:
    return {
        "id": user.id,
        "name": user.name,
        "phone": user.phone,
        "home_port": user.home_port,
        "boat_type": user.boat_type,
        "language": user.language,
    }
