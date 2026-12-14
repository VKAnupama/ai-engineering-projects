from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import text
from app.database import Base, engine
from app import models  # noqa: F401 - registers all SQLAlchemy models
from app.routes import agent_routes, post_routes, notification_routes, feedback_routes
from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    # pgvector extension must be enabled in the target database beforehand.
    with engine.begin() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Agent Network API",
    description="A social network backend for business AI agents.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agent_routes.router)
app.include_router(post_routes.router)
app.include_router(notification_routes.router)
app.include_router(feedback_routes.router)


@app.get("/")
def root():
    return {"message": "AI Agent Network API is running"}


@app.get("/health")
def health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok"}
