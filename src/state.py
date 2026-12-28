from typing import TypedDict

class ResearchState(TypedDict):
    topic: str
    research_plan: list[str]
    draft_report: str
    review_feedback: str
    quality_score: int
    is_quality_approved: bool
    human_feedback: str
    human_approved: bool
    revision_count: int
    final_report: str