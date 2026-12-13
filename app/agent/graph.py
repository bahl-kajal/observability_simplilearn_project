"""Graph wiring: fan out, fan in, then a capped improvement loop."""
from functools import lru_cache

from langgraph.graph import END, START, StateGraph

from app.agent import nodes
from app.agent.state import State
from app.config import get_settings


def route_after_evaluation(state: State) -> str:
    s = get_settings()
    needs_work = state["quality_score"] < s.quality_threshold
    if needs_work and state["improvement_count"] < s.max_improvements:
        return "improve"
    return "end"


@lru_cache
def build_workflow():
    workflow = StateGraph(State)

    workflow.add_node("basic", nodes.generate_basic_description)
    workflow.add_node("features", nodes.add_features)
    workflow.add_node("audience", nodes.identify_audience)
    workflow.add_node("seo", nodes.generate_seo_keywords)
    workflow.add_node("marketing", nodes.create_marketing_message)
    workflow.add_node("final", nodes.polish_final_description)
    workflow.add_node("evaluate", nodes.evaluate_quality)
    workflow.add_node("improve", nodes.improve_description)

    workflow.add_edge(START, "basic")
    # Parallel fan out
    for branch in ("features", "audience", "seo"):
        workflow.add_edge("basic", branch)
    # Fan in: "marketing" waits for all three branches
    workflow.add_edge(["features", "audience", "seo"], "marketing")
    workflow.add_edge("marketing", "final")
    # Loop
    workflow.add_edge("final", "evaluate")
    workflow.add_conditional_edges(
        "evaluate", route_after_evaluation, {"improve": "improve", "end": END}
    )
    workflow.add_edge("improve", "evaluate")
    return workflow.compile()


def run_workflow(product_name: str) -> State:
    initial_state: State = {
        "product_name": product_name,
        "basic_description": "",
        "features_benefits": "",
        "target_audience": "",
        "seo_keywords": "",
        "marketing_message": "",
        "final_description": "",
        "quality_score": 0,
        "improvement_count": 0,
    }
    # Each improvement uses two steps, on top of the fixed part of the graph.
    limit = 10 + 2 * get_settings().max_improvements
    return build_workflow().invoke(initial_state, config={"recursion_limit": limit})
