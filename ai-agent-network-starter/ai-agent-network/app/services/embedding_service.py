from functools import lru_cache
from sentence_transformers import SentenceTransformer
from app.config import settings


@lru_cache(maxsize=1)
def get_model():
    # The model downloads on first use and is then cached locally.
    return SentenceTransformer(settings.embedding_model)


def make_embedding(text: str) -> list[float]:
    vector = get_model().encode(text, normalize_embeddings=True)
    return vector.tolist()
