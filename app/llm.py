from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage
from app.core.config import settings
import structlog

logger = structlog.get_logger()

def get_llm():
    """Создаёт и возвращает экземпляр ChatOllama"""
    llm = ChatOllama(
        base_url=settings.ollama_base_url,
        model=settings.model_name,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
        # format="json",
    )
    logger.info("LLM initialized", model=settings.model_name)
    return llm