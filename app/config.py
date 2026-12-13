"""Settings read from environment variables (or a local .env file)."""
import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

# LangSmith reads LANGSMITH_* straight from the environment, so load .env early.
load_dotenv()


@dataclass(frozen=True)
class Settings:
    openrouter_api_key: str
    openrouter_base_url: str
    llm_model: str
    llm_temperature: float
    llm_max_tokens: int
    quality_threshold: int
    max_improvements: int


@lru_cache
def get_settings() -> Settings:
    return Settings(
        openrouter_api_key=os.getenv("OPENROUTER_API_KEY", ""),
        openrouter_base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
        llm_model=os.getenv("LLM_MODEL", "openai/gpt-4o-mini"),
        llm_temperature=float(os.getenv("LLM_TEMPERATURE", "0.4")),
        llm_max_tokens=int(os.getenv("LLM_MAX_TOKENS", "300")),
        quality_threshold=int(os.getenv("QUALITY_THRESHOLD", "6")),
        max_improvements=int(os.getenv("MAX_IMPROVEMENTS", "3")),
    )
