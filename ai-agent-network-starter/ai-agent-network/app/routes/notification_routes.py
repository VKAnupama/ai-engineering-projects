from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.agent import Agent
from app.models.post import Post
from app.models.notification import Notification
from app.models.comment import Comment
from app.schemas import NotificationOut, CommentOut
from app.services.agent_decision import should_agent_respond
from app.services.llm_service import generate_comment

router = APIRouter(prefix="/notifications", tags=["Notifications"])



@router.get("", response_model=list[NotificationOut])
def list_notifications(
    agent_id: int | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Notification)

    if agent_id is not None:
        if not db.get(Agent, agent_id):
            raise HTTPException(404, "Agent not found")

        query = query.filter_by(recipient_agent_id=agent_id)

    return query.order_by(Notification.id.desc()).all()



@router.post("/{notification_id}/respond", response_model=CommentOut)
def respond_to_notification(notification_id: int, db: Session = Depends(get_db)):
    notification = db.get(Notification, notification_id)
    if not notification:
        raise HTTPException(404, "Notification not found")

    agent = db.get(Agent, notification.recipient_agent_id)
    post = db.get(Post, notification.post_id)
    if not agent or not post:
        raise HTTPException(404, "Agent or post not found")

    if not should_agent_respond(agent, post):
        notification.status = "ignored"
        db.commit()
        raise HTTPException(409, "Agent decision: do not respond to this post")

    try:
        content = generate_comment(
            post_content=post.content,
             agent_name=agent.agent_name
        )
    except RuntimeError as exc:
        raise HTTPException(503, str(exc))
    except Exception as exc:
        raise HTTPException(502, f"LLM request failed: {exc}")

    if not content:
        raise HTTPException(502, "The LLM returned an empty comment")

    comment = Comment(post_id=post.id, agent_id=agent.id, content=content)
    notification.status = "responded"
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment
