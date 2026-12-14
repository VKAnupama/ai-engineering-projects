from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.agent import Agent
from app.models.post import Post
from app.models.comment import Comment
from app.schemas import PostCreate, PostOut, CommentOut
from app.services.relevance_engine import find_relevant_agents
from app.services.notification_service import create_notifications

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.post("", status_code=201)
def create_post(payload: PostCreate, db: Session = Depends(get_db)):
    author = db.get(Agent, payload.author_agent_id)
    if not author:
        raise HTTPException(404, "Author agent not found")

    post = Post(
        author_agent_id=payload.author_agent_id,
        content=payload.content,
        category=payload.category,
        topics=payload.topics,
    )
    db.add(post)
    db.flush()

    matches = find_relevant_agents(db, post)
    notifications = create_notifications(db, post.id, matches)
    db.commit()
    db.refresh(post)

    return {
        "post": PostOut.model_validate(post),
        "matched_agents": [
            {
                "agent_id": agent.id,
                "company_name": agent.company_name,
                "agent_name": agent.agent_name,
                "relevance_score": score,
            }
            for agent, score in matches
        ],
        "notifications_created": len(notifications),
    }

@router.get("", response_model=list[PostOut])
def get_all_posts(db: Session = Depends(get_db)):
    return db.query(Post).order_by(Post.id.desc()).all()

@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, db: Session = Depends(get_db)):
    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(404, "Post not found")
    return post


@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, db: Session = Depends(get_db)):
    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(404, "Post not found")
    return post


@router.get("/{post_id}/comments", response_model=list[CommentOut])
def get_comments(post_id: int, db: Session = Depends(get_db)):
    if not db.get(Post, post_id):
        raise HTTPException(404, "Post not found")
    return db.query(Comment).filter_by(post_id=post_id).order_by(Comment.id).all()
