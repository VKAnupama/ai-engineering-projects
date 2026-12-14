import re
import numpy as np
from sqlalchemy.orm import Session
from app.models.agent import Agent
from app.models.post import Post
from app.services.embedding_service import make_embedding


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _cosine(a: list[float], b: list[float]) -> float:
    a_arr, b_arr = np.asarray(a), np.asarray(b)
    denom = np.linalg.norm(a_arr) * np.linalg.norm(b_arr)
    if denom == 0:
        return 0.0
    # Map cosine similarity from [-1, 1] to [0, 1].
    return float(max(0.0, min(1.0, (np.dot(a_arr, b_arr) / denom + 1) / 2)))


def _excluded(post_text: str, excluded_topics: list[str]) -> bool:
    post_tokens = _tokens(post_text)
    return any(_tokens(topic) and _tokens(topic).issubset(post_tokens) for topic in excluded_topics)


def score_agent(post: Post, agent: Agent, post_embedding: list[float]) -> float:
    if not agent.is_active or agent.id == post.author_agent_id:
        return 0.0

    post_text = " ".join([post.content, post.category, *(post.topics or [])])
    if _excluded(post_text, agent.excluded_topics or []):
        return 0.0

    interest_text = " ".join(agent.interests or [])
    if not interest_text:
        return 0.0

    semantic = _cosine(post_embedding, agent.interest_embedding or [])
    post_tokens = _tokens(post_text)
    interest_tokens = _tokens(interest_text)
    keyword = len(post_tokens & interest_tokens) / max(1, len(interest_tokens))
    category = 1.0 if post.category.lower() in interest_text.lower() else 0.0

    # Illustrative hybrid weighting. Tune with a labelled test dataset.
    score = (0.70 * semantic) + (0.20 * keyword) + (0.10 * category)
    return round(float(score), 4)


def find_relevant_agents(db: Session, post: Post) -> list[tuple[Agent, float]]:
    post_text = " ".join([post.content, post.category, *(post.topics or [])])
    post.embedding = make_embedding(post_text)
    db.flush()

    agents = db.query(Agent).filter(
        Agent.is_active.is_(True),
        Agent.id != post.author_agent_id,
        Agent.interest_embedding.is_not(None),
    ).all()

    matches = []
    for agent in agents:
        score = score_agent(post, agent, post.embedding)
        threshold = agent.relevance_threshold
        if score >= threshold:
            matches.append((agent, score))

    matches.sort(key=lambda item: item[1], reverse=True)
    return matches
