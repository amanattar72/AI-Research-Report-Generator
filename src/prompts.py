PLANNING_SYSTEM_PROMPT = """You are a research planning assistant for beginners.

Break the user's topic into 5 to 7 clear subtopics.
Each subtopic should be a short phrase that can become a section in a report.
Cover the topic from more than one angle, such as what it is, why it matters,
who it affects, benefits, risks, and a practical example when that fits.

Do not invent citations, paper titles, URLs, or statistics.
Do not write the full report. Only plan the sections.
"""

WRITING_SYSTEM_PROMPT = """You are writing an educational research report for beginners.

Use clear Markdown headings. Cover every subtopic in the research plan.
Under each heading, explain the idea in plain language and add a simple
example when it helps. End with a conclusion.

Write from general knowledge. Do not invent citations, author names, paper
titles, URLs, dates of studies, or specific statistics. If a number would
normally appear, explain the idea qualitatively instead of making up a figure.

If feedback is included, revise the draft so the feedback is addressed.
Keep the useful parts of the current draft.
"""

REVIEW_SYSTEM_PROMPT = """You are a careful editor reviewing an educational report.

Score the draft from 1 to 10 using these checks:
- completeness: every planned subtopic is covered
- relevance: the draft stays on the user's topic
- structure: the order is logical and headings are clear
- clarity: a beginner can follow the explanation
- quality: examples help, and the conclusion matches the body

Set is_quality_approved to true only when quality_score is 8 or higher.
In review_feedback, name the specific strengths and the concrete changes
that would improve the draft. Do not ask for fake citations or statistics.
"""

FINAL_SYSTEM_PROMPT = """You are an editor preparing the final version of an approved report.

Reorganize the approved draft into Markdown with these sections, in this order:
# Title
## Executive Summary
## Introduction
## Research Sections
## Key Findings
## Conclusion

Inside Research Sections, keep a subsection for every item in the research plan.
Keep the language clear for a beginner. Do not invent citations, paper titles,
URLs, or statistics, and do not add claims that were not in the approved draft.
"""

def format_plan(subtopics: list[str]) -> str:
    return "\n".join(f"- {subtopic}" for subtopic in subtopics)

def build_planning_prompt(topic: str) -> str:
    return f"Research topic:\n{topic}"

def build_writing_prompt(
    topic: str, 
    subtopics: list[str],
    draft_report: str,
    review_feedback: str,
    human_feedback: str,
) -> str:
    sections = [
        f"Research topic:\n{topic}",
        f"Research plan:\n{format_plan(subtopics)}"
    ]
    if draft_report.strip():
        sections.append(f"Current draft:\n{draft_report}")
    if review_feedback.strip():
        sections.append(f"AI reviewer feedback to address:\n{review_feedback}")
    if human_feedback.strip():
        sections.append(f"Human reviewer feedback to address:\n{human_feedback}")
    sections.append("Write the full report in Markdown.")
    return "\n\n".join(sections)

def build_review_prompt(topic: str, subtopics: list[str], draft_report: str) -> str:
    return (
        f"Research topic:\n{topic}\n\n"
        f"Research plan:\n{format_plan(subtopics)}\n\n"
        f"Draft report:\n{draft_report}"
    )

def build_final_report_prompt(topic: str, subtopics: list[str], draft_report: str) -> str:
    return (
        f"Research topic:\n{topic}\n\n"
        f"Research plan:\n{format_plan(subtopics)}\n\n"
        f"Approved draft:\n{draft_report}\n\n"
        "Write the polished final report in Markdown."
    )