from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Any
from app.dependencies import get_current_active_user, get_db
from app.db import models
from app.core.utils import log_event

router = APIRouter()


@router.get("/overview")
def overview(current_user: models.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    notifications = db.query(models.Notification).filter(models.Notification.user_id == current_user.id, models.Notification.is_read == False).count()
    activities = db.query(models.Activity).filter(models.Activity.user_id == current_user.id).order_by(models.Activity.created_at.desc()).limit(8).all()
    stats = {
        "members": db.query(models.User).count(),
        "active_sessions": 87,
        "notifications": notifications,
        "tasks_completed": 28,
    }
    log_event("dashboard.view", f"Dashboard viewed by {current_user.email}")
    return {
        "stats": stats,
        "activities": [
            {"action": activity.action, "detail": activity.detail, "created_at": activity.created_at.isoformat()}
            for activity in activities
        ],
    }


@router.get("/analytics")
def analytics(current_user: models.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    if current_user.role and current_user.role.name == "admin":
        total_revenue = 32940
    else:
        total_revenue = 1210
    chart = {
        "labels": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "values": [45, 80, 60, 95, 70, 120, 110],
    }
    return {"total_revenue": total_revenue, "chart": chart, "conversion": 12.7}


@router.post("/activity")
def add_activity(action: str, detail: str = "", current_user: models.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    activity = models.Activity(user_id=current_user.id, action=action, detail=detail)
    db.add(activity)
    db.commit()
    log_event("dashboard.activity", f"Activity added for {current_user.email}: {action}")
    return {"detail": "Activity recorded"}
