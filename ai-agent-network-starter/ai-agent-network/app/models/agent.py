from sqlalchemy import String, Text, Boolean, Float, JSON
from sqlalchemy.orm import Mapped, mapped_column
from pgvector.sqlalchemy import Vector
from app.database import Base


class Agent(Base):
    __tablename__ = "agents"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    company_name: Mapped[str] = mapped_column(String(120), index=True)
    agent_name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text, default="")
    interests: Mapped[list] = mapped_column(JSON, default=list)
    excluded_topics: Mapped[list] = mapped_column(JSON, default=list)
    interest_embedding: Mapped[list | None] = mapped_column(Vector(384), nullable=True)
    relevance_threshold: Mapped[float] = mapped_column(Float, default=0.45)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
