"""
Authentication & Role Session API Routes.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from config import settings
from auth.permissions import ROLE_PERMISSIONS
from auth.security import create_access_token, get_current_user, verify_password
from database.session import get_db
from models.entities import User
from schemas.api_schemas import LoginRequest, QuickRoleRequest
from services.audit_service import record_audit_log

router = APIRouter(prefix="/api/auth", tags=["Authentication & RBAC"])


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == payload.username, User.is_active.is_(True)).first()
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password.")
    token = create_access_token(user.username, user.role_name)
    record_audit_log(
        db=db,
        actor_username=user.username,
        actor_role=user.role_name,
        action="USER_LOGIN",
        module="auth",
        target_type="user",
        target_id=str(user.id),
        summary=f"Authenticated session started for role '{user.role_name}'.",
        auto_commit=True,
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role_name,
            "permissions": sorted(ROLE_PERMISSIONS.get(user.role_name, set())),
        },
    }


@router.post("/quick-role")
def switch_demo_role(payload: QuickRoleRequest, db: Session = Depends(get_db)):
    """Issues a genuine signed JWT for one of the 5 seeded RBAC evaluation personas (disabled in production when DEMO_MODE=false)."""
    if settings.environment.lower() == "production" and not settings.demo_mode:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demo quick-role switching is disabled in production. Use credentialed /api/auth/login.",
        )
    user = db.query(User).filter(User.role_name == payload.role_name, User.is_active.is_(True)).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role persona not found.")
    token = create_access_token(user.username, user.role_name)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role_name,
            "permissions": sorted(ROLE_PERMISSIONS.get(user.role_name, set())),
        },
    }


@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "role": current_user.role_name,
        "permissions": sorted(ROLE_PERMISSIONS.get(current_user.role_name, set())),
    }