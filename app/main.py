from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from app.core.config import settings
from app.llm import get_llm
import structlog

logger = structlog.get_logger()

app = FastAPI(
    title="Local Research Agent",
    description="Локальный AI-агент на LangGraph + Ollama",
    version="0.1.0",
)

llm = get_llm()  # инициализируем один раз при старте


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    model: str


@app.get("/health")
async def health_check():
    return {"status": "healthy", "model": settings.model_name}


@app.post("/chat", response_model=ChatResponse)
async def simple_chat(request: ChatRequest):
    try:
        logger.info("Received chat request", message=request.message[:100])

        messages = [HumanMessage(content=request.message)]
        response = llm.invoke(messages)

        logger.info("LLM response received", length=len(response.content))

        return ChatResponse(
            response=response.content.strip(),
            model=settings.model_name
        )
    except Exception as e:
        logger.error("Error in /chat endpoint", error=str(e))
        raise HTTPException(status_code=500, detail=f"LLM error: {str(e)}")
