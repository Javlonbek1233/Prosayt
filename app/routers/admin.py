from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.dependencies import get_admin_user, get_db
from app.db import models
from app.db.schemas import UserResponse
from app.core.utils import log_event

router = APIRouter()


@router.get("/users")
def list_users(admin_user: models.User = Depends(get_admin_user), db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    return [
        UserResponse(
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
        for user in users
    ]


@router.put("/users/{user_id}/status")
def update_user_status(user_id: int, is_active: bool, admin_user: models.User = Depends(get_admin_user), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.is_active = is_active
    db.add(user)
    db.commit()
    log_event("admin.user_status", f"{admin_user.email} changed status for {user.email}")
    return {"detail": "User status updated"}


@router.get("/search")
def admin_search(query: str, admin_user: models.User = Depends(get_admin_user), db: Session = Depends(get_db)):
    results = db.query(models.User).filter(models.User.full_name.ilike(f"%{query}%") | models.User.email.ilike(f"%{query}%")).all()
    return [{"id": user.id, "email": user.email, "name": user.full_name} for user in results]
