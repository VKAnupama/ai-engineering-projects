from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.notification import Notification
from app.models.feedback import Feedback
from app.schemas import FeedbackCreate
from app.models.agent import Agent
from app.models.post import Post

router = APIRouter(prefix="/notifications", tags=["Feedback"])


@router.post("/{notification_id}/feedback", status_code=201)
def submit_feedback(notification_id: int, payload: FeedbackCreate, db: Session = Depends(get_db)):
    notification = db.get(Notification, notification_id)
    if not notification:
        raise HTTPException(404, "Notification not found")

    feedback = Feedback(
        notification_id=notification_id,
        is_relevant=payload.is_relevant,
        comment=payload.comment,
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return {
        "message": "Feedback saved",
        "feedback_id": feedback.id,
        "is_relevant": feedback.is_relevant,
    }


@router.get("/feedback",)
def get_all_feedback(db: Session = Depends(get_db)):
    return db.query(Feedback).order_by(Feedback.id.desc()).all()
