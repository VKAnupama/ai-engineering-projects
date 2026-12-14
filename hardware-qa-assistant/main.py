from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from chatbot.conversation import Conversation
from security.tool_registry import run_tool
from chatbot.llm import answer_question

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="Hardware Q&A Assistant")
app.mount("/static", StaticFiles(directory=BASE_DIR / "frontend"), name="static")
conversation = Conversation()

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return FileResponse(BASE_DIR / "frontend" / "index.html")

@app.get("/api/hardware")
def hardware_summary():
    results = {}
    for name in ("cpu", "memory", "storage", "gpu", "motherboard"):
        results[name] = run_tool(name)
    return results

@app.post("/api/chat")
def chat(request: ChatRequest):
    question = request.message.strip()
    if not question:
        return {"answer": "Please enter a question.", "tool": None}
    history = conversation.get_history()
    result = answer_question(question, history, run_tool)
    conversation.add("user", question)
    conversation.add("assistant", result["answer"])
    return result
