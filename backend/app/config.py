"""
CareerOS Backend — Configuration
"""
from typing import List
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # LLM Configuration
    gemini_api_key: str = ""
    groq_api_key: str = ""
    llm_provider: str = "gemini"
    enable_groq_fallback: bool = True

    # App Configuration
    app_name: str = "CareerOS"
    debug: bool = False
    cors_origins: List[str] = ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
