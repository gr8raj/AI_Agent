from pydantic import BaseModel, Field
from typing import Literal

class ChatRequest(BaseModel):
    question: str = Field(min_length=4, max_length=2000)
    conversation_id: str | None = None

class Citation(BaseModel):
    source: str
    excerpt: str

class AgentStep(BaseModel):
    agent: str
    status: Literal["completed", "skipped"]
    detail: str

class ChatResponse(BaseModel):
    answer: str
    intent: str
    agents: list[AgentStep]
    citations: list[Citation] = []
    cached: bool = False
    safety_note: str = "Demo data only; verify insights before operational decisions."
