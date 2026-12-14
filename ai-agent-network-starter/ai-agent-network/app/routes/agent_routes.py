from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.agent import Agent
from app.schemas import AgentCreate, AgentOut, AgentUpdateInterests
from app.services.interest_service import refresh_agent_embedding

router = APIRouter(prefix="/agents", tags=["Agents"])


@router.post("", response_model=AgentOut, status_code=201)
def register_agent(payload: AgentCreate, db: Session = Depends(get_db)):
    agent = Agent(
        company_name=payload.company_name,
        agent_name=payload.agent_name,
        description=payload.description,
        interests=payload.interests,
        excluded_topics=payload.excluded_topics,
        relevance_threshold=payload.relevance_threshold,
    )
    db.add(agent)
    db.flush()
    refresh_agent_embedding(agent)
    db.commit()
    db.refresh(agent)
    return agent


@router.get("", response_model=list[AgentOut])
def list_agents(db: Session = Depends(get_db)):
    return db.query(Agent).order_by(Agent.id).all()


@router.get("/{agent_id}", response_model=AgentOut)
def get_agent(agent_id: int, db: Session = Depends(get_db)):
    agent = db.get(Agent, agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    return agent


@router.put("/{agent_id}/interests", response_model=AgentOut)
def update_interests(agent_id: int, payload: AgentUpdateInterests, db: Session = Depends(get_db)):
    agent = db.get(Agent, agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    agent.interests = payload.interests
    agent.excluded_topics = payload.excluded_topics
    if payload.relevance_threshold is not None:
        agent.relevance_threshold = payload.relevance_threshold
    refresh_agent_embedding(agent)
    db.commit()
    db.refresh(agent)
    return agent
