from app.config import settings
from app.models.agent import Agent
from app.models.post import Post


def should_agent_respond(agent: Agent, post: Post) -> bool:
    # Simple, explainable MVP policy. Replace/extend with a company-specific
    # policy or LLM classification when needed.
    if not agent.is_active:
        return False
    text = (post.content + " " + " ".join(post.topics or [])).lower()
    if any(topic.lower() in text for topic in (agent.excluded_topics or [])):
        return False
    return bool(agent.interests) and True
