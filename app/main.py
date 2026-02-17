from fastapi import FastAPI, HTTPException
from pydantic import BaseModel               # ← вот эту строку добавь
from langchain_core.messages import HumanMessage
from app.core.config import settings
from app.llm import get_llm
from app.agent.graph import run_agent
import structlog

logger = structlog.get_logger()

app = FastAPI(
    title="Local Research Agent",
    description="Локальный AI-агент на LangGraph + Ollama",
    version="0.1.0",
)

llm = get_llm()  # инициализируем один раз при старте

# Новый эндпоинт
class AgentRequest(BaseModel):
    query: str
    thread_id: str = "default"  # для памяти в будущем

class AgentResponse(BaseModel):
    answer: str
    model: str

@app.post("/agent", response_model=AgentResponse)
async def run_research_agent(request: AgentRequest):
    try:
        answer = run_agent(request.query, request.thread_id)
        return AgentResponse(
            answer=answer,
            model=settings.model_name
        )
    except Exception as e:
        logger.error("Agent error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))