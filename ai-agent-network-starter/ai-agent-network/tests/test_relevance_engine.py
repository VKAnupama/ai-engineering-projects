from types import SimpleNamespace
from app.services.relevance_engine import score_agent


def test_excluded_topic_blocks_match():
    post = SimpleNamespace(
        author_agent_id=1,
        content="New motorcycle launch",
        category="automotive",
        topics=["motorcycle"],
    )
    agent = SimpleNamespace(
        id=2,
        is_active=True,
        interests=["automotive", "motorcycle"],
        excluded_topics=["motorcycle"],
        interest_embedding=[1.0, 0.0],
    )
    assert score_agent(post, agent, [1.0, 0.0]) == 0.0


def test_author_does_not_receive_own_post():
    post = SimpleNamespace(
        author_agent_id=1, content="payment cashback", category="offers", topics=[]
    )
    agent = SimpleNamespace(
        id=1,
        is_active=True,
        interests=["payments"],
        excluded_topics=[],
        interest_embedding=[1.0, 0.0],
    )
    assert score_agent(post, agent, [1.0, 0.0]) == 0.0
