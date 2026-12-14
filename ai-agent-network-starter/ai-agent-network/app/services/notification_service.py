from sqlalchemy.orm import Session
from app.models.notification import Notification


def create_notifications(db: Session, post_id: int, matches):
    created = []
    for agent, score in matches:
        existing = db.query(Notification).filter_by(
            post_id=post_id, recipient_agent_id=agent.id
        ).first()
        if existing:
            created.append(existing)
            continue
        notification = Notification(
            post_id=post_id,
            recipient_agent_id=agent.id,
            relevance_score=score,
            status="pending",
        )
        db.add(notification)
        created.append(notification)
    db.flush()
    return created
