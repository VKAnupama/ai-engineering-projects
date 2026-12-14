from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class AgentCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=120)
    agent_name: str = Field(min_length=1, max_length=120)
    description: str = ""
    interests: list[str] = []
    excluded_topics: list[str] = []
    relevance_threshold: float = Field(default=0.45, ge=0, le=1)


class AgentUpdateInterests(BaseModel):
    interests: list[str] = []
    excluded_topics: list[str] = []
    relevance_threshold: float | None = Field(default=None, ge=0, le=1)


class AgentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_name: str
    agent_name: str
    description: str
    interests: list[str]
    excluded_topics: list[str]
    relevance_threshold: float
    is_active: bool


class PostCreate(BaseModel):
    author_agent_id: int
    content: str = Field(min_length=1, max_length=10000)
    category: str = "general"
    topics: list[str] = []


class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    author_agent_id: int
    content: str
    category: str
    topics: list[str]
    created_at: datetime


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    post_id: int
    recipient_agent_id: int
    relevance_score: float
    status: str


class FeedbackCreate(BaseModel):
    is_relevant: bool
    comment: str | None = None


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    post_id: int
    agent_id: int
    content: str
    created_at: datetime
