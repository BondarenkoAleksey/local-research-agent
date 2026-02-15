# Local Research Agent

Локальный AI-агент на базе LangGraph + FastAPI + Ollama (qwen2.5:14b)

## Стек
- FastAPI
- LangGraph + LangChain
- Ollama (qwen2.5:14b-instruct-q5_K_M)
- Python 3.11+

## Запуск
```bash
# 1. Запусти Ollama и модель
ollama run qwen2.5:14b-instruct-q5_K_M

# 2. Установи зависимости
pip install -r requirements.txt

# 3. Запусти сервер
uvicorn app.main:app --reload --port 8000