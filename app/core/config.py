from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    ollama_base_url: str = "http://localhost:11434"
    model_name: str = "qwen2.5:14b-instruct-q5_K_M"
    temperature: float = 0.7
    max_tokens: int = 2048

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()