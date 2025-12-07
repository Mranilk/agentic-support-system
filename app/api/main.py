from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Optional

from app.agents.orchestrator import orchestrator

app = FastAPI(title="Gemini Agentic Customer Support API")

class ChatRequest(BaseModel):
    message: str = Field(..., description="User message")
    session_id: Optional[str] = Field(None, description="Conversation session id")

class ChatResponse(BaseModel):
    answer: str
    session_id: str
    request_id: str
    plan: list
    tool_results: list
    router: dict
    review: dict | None = None
    flags: dict | None = None


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    session_id = req.session_id or "session_default"  # you can generate UUIDs in frontend
    result = orchestrator.handle_user_query(session_id, req.message)
    return ChatResponse(**result)
