"""Graph nodes. Each takes the state and returns only the keys it updates."""
import logging
import random

from langchain_core.messages import HumanMessage, SystemMessage

from app.agent.state import State
from app.llm import get_llm

logger = logging.getLogger(__name__)


def generate_basic_description(state: State):
    response = get_llm().invoke([
        SystemMessage(content="You generate short product descriptions."),
        HumanMessage(content=f"Write a brief description of '{state['product_name']}'."),
    ])
    return {"basic_description": response.content}


# ----------- PARALLEL NODES -----------

def add_features(state: State):
    response = get_llm().invoke(
        f"List key features and benefits:\n{state['basic_description']}"
    )
    return {"features_benefits": response.content}


def identify_audience(state: State):
    response = get_llm().invoke(
        f"Who is the ideal target audience for this product?\n{state['basic_description']}"
    )
    return {"target_audience": response.content}


def generate_seo_keywords(state: State):
    response = get_llm().invoke(
        f"Generate SEO keywords for this product:\n{state['basic_description']}"
    )
    return {"seo_keywords": response.content}


# ----------- MERGE NODE -----------

def create_marketing_message(state: State):
    combined = (
        f"Features:\n{state['features_benefits']}\n\n"
        f"Audience:\n{state['target_audience']}\n\n"
        f"SEO:\n{state['seo_keywords']}\n"
    )
    response = get_llm().invoke(f"Create a compelling marketing message using:\n{combined}")
    return {"marketing_message": response.content}


# ----------- FINAL POLISH -----------

def polish_final_description(state: State):
    response = get_llm().invoke(f"Polish and finalize:\n{state['marketing_message']}")
    return {"final_description": response.content}


# ----------- QUALITY CHECK (LOOP CONTROL) -----------

def evaluate_quality(state: State):
    """Simulated quality score, same as the notebook. Swap in LLM scoring later."""
    score = random.randint(3, 7)
    logger.info("Quality score: %s", score)
    return {"quality_score": score}


def improve_description(state: State):
    response = get_llm().invoke(
        "Improve this product description to make it more persuasive:\n"
        f"{state['final_description']}"
    )
    return {
        "final_description": response.content,
        "improvement_count": state["improvement_count"] + 1,
    }
