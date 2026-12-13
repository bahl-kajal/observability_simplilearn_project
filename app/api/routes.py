import logging

import openai
from fastapi import APIRouter, HTTPException

from app.agent.graph import run_workflow
from app.config import get_settings
from app.schemas import ProductRequest, ProductResponse

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


# A plain "def" route runs in FastAPI's thread pool, so the blocking
# graph call does not freeze the server.
@router.post("/api/v1/descriptions", response_model=ProductResponse)
def create_description(request: ProductRequest):
    if not get_settings().openrouter_api_key:
        raise HTTPException(503, "OPENROUTER_API_KEY is not set. Add it to .env and restart.")
    try:
        return run_workflow(request.product_name)
    except openai.APIError as exc:
        logger.exception("LLM provider call failed")
        raise HTTPException(502, f"LLM provider error: {type(exc).__name__}") from exc
