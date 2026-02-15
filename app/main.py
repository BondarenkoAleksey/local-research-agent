from fastapi import FastAPI
from app.core.config import settings

app = FastAPI(
    title="Local Research Agent",
    description="Локальный AI-агент на LangGraph + Ollama",
    version="0.1.0",
)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "model": settings.model_name}