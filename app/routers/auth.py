from datetime import timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.security import create_access_token, get_password_hash, verify_password
from app.core.utils import create_token_payload, log_event
from app.db import models
from app.db.database import get_db
from app.db.schemas import Token, UserCreate, UserResponse, UserUpdate
from app.services.mail import send_email
from app.dependencies import get_current_active_user

router = APIRouter()


@router.post("/register", response_model=UserResponse)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    role = db.query(models.Role).filter(models.Role.name == "user").first()
    user = models.User(
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=get_password_hash(user_in.password),
        role=role,
        bio="Welcome to Ocean Nexus.",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token({"sub": str(user.id), "email": user.email, "type": "verify"}, expires_delta=timedelta(hours=24))
    verification_link = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    send_email(
        subject="Verify your Ocean Nexus email",
        recipient=user.email,
        html_content=f"<h1>Welcome {user.full_name}</h1><p>Verify your account: <a href=\"{verification_link}\">Activate</a></p>",
    )
    log_event("user.register", f"User {user.email} registered")
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        bio=user.bio,
        avatar_url=user.avatar_url,
        is_active=user.is_active,
        is_verified=user.is_verified,
        role_name=user.role.name if user.role else None,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive account")
    access_token = create_access_token(
        data={"sub": str(user.id), "email": user.email, "type": "access"},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    log_event("user.login", f"{user.email} logged in")
    return Token(access_token=access_token)


@router.get("/verify-email")
def verify_email(token: str, db: Session = Depends(get_db)):
    from app.core.security import decode_token

    data = decode_token(token)
    if not data or data.get("type") != "verify":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid token")
    user = db.query(models.User).filter(models.User.id == int(data["sub"])) .first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.is_verified = True
    db.add(user)
    db.commit()
    return JSONResponse({"detail": "Email successfully verified"})


@router.post("/request-password-reset")
def request_password_reset(email: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Email not found")
    token = create_access_token({"sub": str(user.id), "email": user.email, "type": "reset"}, expires_delta=timedelta(hours=2))
    reset_link = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    send_email(
        subject="Ocean Nexus password reset",
        recipient=user.email,
        html_content=f"<p>Reset your password with this link:</p><a href=\"{reset_link}\">Reset password</a>",
    )
    log_event("user.password_reset_request", f"Password reset requested for {email}")
    return JSONResponse({"detail": "Password reset email sent"})


@router.post("/reset-password")
def reset_password(token: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    from app.core.security import decode_token

    data = decode_token(token)
    if not data or data.get("type") != "reset":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid token")
    user = db.query(models.User).filter(models.User.id == int(data["sub"])) .first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.hashed_password = get_password_hash(password)
    db.add(user)
    db.commit()
    log_event("user.password_reset", f"Password reset for {user.email}")
    return JSONResponse({"detail": "Password has been reset"})


@router.get("/me", response_model=UserResponse)
def read_current_user(current_user: models.User = Depends(get_current_active_user)):
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        bio=current_user.bio,
        avatar_url=current_user.avatar_url,
        is_active=current_user.is_active,
        is_verified=current_user.is_verified,
        role_name=current_user.role.name if current_user.role else None,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at,
    )


@router.put("/profile", response_model=UserResponse)
def update_profile(payload: UserUpdate, current_user: models.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    for key, value in payload.dict(exclude_unset=True).items():
        setattr(current_user, key, value)
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    log_event("user.profile_update", f"{current_user.email} updated profile")
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        bio=current_user.bio,
        avatar_url=current_user.avatar_url,
        is_active=current_user.is_active,
        is_verified=current_user.is_verified,
        role_name=current_user.role.name if current_user.role else None,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at,
    )


@router.post("/upload-avatar")
def upload_avatar(file: UploadFile = File(...), current_user: models.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    file_location = f"/static/uploads/{current_user.id}_{file.filename}"
    current_user.avatar_url = file_location
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    log_event("user.avatar_upload", f"{current_user.email} uploaded avatar")
    return {"avatar_url": file_location}
