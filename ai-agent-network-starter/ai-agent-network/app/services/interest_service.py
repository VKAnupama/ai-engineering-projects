from app.services.embedding_service import make_embedding


def build_interest_text(interests: list[str], description: str = "") -> str:
    parts = [description.strip()] if description.strip() else []
    parts.extend(item.strip() for item in interests if item.strip())
    return ". ".join(parts) or "general business updates"


def refresh_agent_embedding(agent) -> None:
    agent.interest_embedding = make_embedding(
        build_interest_text(agent.interests or [], agent.description or "")
    )
