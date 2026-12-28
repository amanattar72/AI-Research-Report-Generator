from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END
from nodes import (
    research_planning_node,
    research_writing_node,
    ai_review_node,
    human_feedback_node,
    final_report_node,
)
from state import ResearchState
MAX_REVISIONS = 3

def route_after_ai_review(state: ResearchState) -> str:
    if state.get("is_quality_approved") is True:
        return "human_feedback"
    if int(state.get("revision_count", 0)) >= MAX_REVISIONS:
        return "human_feedback"
    return "research_writing"

def route_after_human_feedback(state: ResearchState) -> str:
    if state.get("human_approved") is True:
        return "final_report"
    return "research_writing"

def build_research_graph():
    builder = StateGraph(ResearchState)
    builder.add_node("research_planning", research_planning_node)
    builder.add_node("research_writing", research_writing_node)
    builder.add_node("ai_review", ai_review_node)
    builder.add_node("human_feedback", human_feedback_node)
    builder.add_node("final_report", final_report_node)

    builder.add_edge(START, "research_planning")
    builder.add_edge("research_planning", "research_writing")
    builder.add_edge("research_writing", "ai_review")
    builder.add_conditional_edges(
        "ai_review",
        route_after_ai_review,
        {
            "research_writing": "research_writing",
            "human_feedback": "human_feedback",
        },
    )
    builder.add_conditional_edges(
        "human_feedback",
        route_after_human_feedback,
        {
            "research_writing": "research_writing",
            "final_report": "final_report",
        }
    )
    builder.add_edge("final_report", END)

    return builder.compile(checkpointer=MemorySaver())