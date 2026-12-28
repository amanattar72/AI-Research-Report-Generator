import uuid
import streamlit as st
st.set_page_config(page_title="AI Research & Report Generator", page_icon="📝", layout="wide",)
try:
    from graph import MAX_REVISIONS, build_research_graph
    from langgraph.types import Command
    from nodes import QUALITY_APPROVAL_THRESHOLD, configured_model_name, load_project_env
except ModuleNotFoundError as exc:
    st.title("AI Research & Report Generator")
    st.error(
        f"Required package or module missing: {exc.name}. "
        "Run: pip install -r requirements.txt"
    )
    st.stop()
RECURSION_LIMIT = 80

STAGE_LABELS = {
    "research_planning": "Research Planning",
    "research_writing": "Report Writing",
    "ai_review": "AI Review",
    "human_feedback": "Human Review",
    "final_report": "Final Report",
}

STAGE_ORDER = [
    "Research Planning",
    "Report Writing",
    "AI Review",
    "Human Review",
    "Final Report",
]

def initial_state(topic: str) -> dict:
    return {
        "topic": topic,
        "research_plan": [],
        "draft_report": "",
        "review_feedback": "",
        "quality_score": 0,
        "is_quality_approved": False,
        "human_feedback": "",
        "human_approved": False,
        "revision_count": 0,
        "final_report": "",
    }

def init_session_state():
    defaults = {
        "thread_id": "",
        "status": "idle",
        "topic": "",
        "workflow_state": {},
        "activity_log": [],
        "current_stage": "",
        "pause_message": "",
        "error_message": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def get_graph():
    if "graph" not in st.session_state:
        st.session_state.graph = build_research_graph()
    return st.session_state.graph

def make_config(thread_id: str) -> dict:
    return {
        "configurable": {"thread_id": thread_id},
        "recursion_limit": RECURSION_LIMIT,
    }

def reset_workflow():
    graph = st.session_state.get("graph")
    st.session_state.clear()
    if graph is not None:
        st.session_state.graph = graph
    init_session_state()

def remember_stage(label: str):
    activity_log = list(st.session_state.activity_log)
    activity_log.append(label)
    st.session_state.activity_log = activity_log
    if label in STAGE_ORDER:
        st.session_state.current_stage = label

def snapshot_interrupts(snapshot) -> list:
    found = list(getattr(snapshot, "interrupts", ()) or ())
    if found:
        return found
    for task in getattr(snapshot, "tasks", ()) or ():
        found.extend(list(getattr(task, "interrupts", ()) or ()))
    return found

def message_from_interrupt(value) -> str:
    if isinstance(value, dict):
        return str(value.get("message", "")).strip()
    if isinstance(value, str):
        return value.strip()
    return ""

def message_from_chunk(chunk: dict) -> str:
    raw = chunk.get("__interrupt__")
    if not raw:
        return ""
    first = raw[0]
    value = getattr(first, "value", first)
    return message_from_interrupt(value)

def read_workflow_state(graph, config: dict) -> dict:
    snapshot = graph.get_state(config)
    values = getattr(snapshot, "values", {}) or {}
    return dict(values)

def run_until_pause(graph, graph_input, config: dict, status_label: str,) -> str:
    saw_interrupt = False
    with st.status(status_label, expanded=True) as status_box:
        try:
            status_box.write("Executing the research workflow...")
            for chunk in graph.stream(graph_input, config, stream_mode="updates",):
                if not isinstance(chunk, dict):
                    continue
                if "__interrupt__" in chunk:
                    saw_interrupt = True
                    pause_message = message_from_chunk(chunk)
                    if pause_message:
                        st.session_state.pause_message = pause_message
                    status_box.write("Waiting for human approval...")
                    continue
                for node_name in chunk:
                    label = STAGE_LABELS.get(node_name)
                    if label is None:
                        continue
                    if node_name == "human_feedback":
                        remember_stage("Human decision recorded")
                    else:
                        remember_stage(label)
                    status_box.write(f"Completed: {label}")
            snapshot = graph.get_state(config)
            st.session_state.workflow_state = dict(getattr(snapshot, "values", {}) or {})
            paused = (saw_interrupt or bool(snapshot_interrupts(snapshot)))
            if paused:
                if not st.session_state.pause_message:
                    interrupts = snapshot_interrupts(snapshot)
                    if interrupts:
                        value = getattr(interrupts[0], "value", "",)
                        st.session_state.pause_message = (message_from_interrupt(value))
                st.session_state.current_stage = "Human Review"
                remember_stage("Waiting for human review")
                status_box.update(label="Waiting for your review", state="complete",)
                return "human_review"
            if st.session_state.workflow_state.get("final_report"):
                st.session_state.current_stage = "Final Report"
                status_box.update(label="Final report is ready", state="complete",)
                return "complete"
            status_box.update(label="Workflow stopped unexpectedly", state="error",)
            raise RuntimeError(
                "The workflow stopped before producing a final report or requesting human approval.")
        except Exception:
            status_box.update(label="Workflow execution failed", state="error",)
            try:
                st.session_state.workflow_state = (read_workflow_state(graph, config))
            except Exception:
                pass
            raise

def start_research(topic: str):
    clean_topic = topic.strip()
    if not clean_topic:
        raise ValueError("Please enter a research topic.")
    thread_id = str(uuid.uuid4())
    st.session_state.thread_id = thread_id
    st.session_state.topic = clean_topic
    st.session_state.activity_log = []
    st.session_state.current_stage = "Research Planning"
    st.session_state.pause_message = ""
    st.session_state.error_message = ""
    st.session_state.workflow_state = initial_state(clean_topic)
    graph = get_graph()
    config = make_config(thread_id)
    st.session_state.status = run_until_pause(graph, initial_state(clean_topic), config, "Generating your research report...",)

def resume_research(approved: bool, feedback: str,):
    if not st.session_state.thread_id:
        raise ValueError("No active research session found.")
    graph = get_graph()
    config = make_config(st.session_state.thread_id)
    decision = {"approved": approved, "feedback": feedback,}
    label = ("Generating final report..." if approved else "Revising research report...")
    st.session_state.status = run_until_pause( graph, Command(resume=decision), config, label,)

def friendly_error(exc: Exception) -> str:
    error = str(exc).strip() or "Unknown error."
    name = type(exc).__name__
    if isinstance(exc, ValueError):
        return error
    if "ConnectionError" in name or "ConnectError" in name:
        return (
            "Cannot connect to Ollama. "
            "Make sure Ollama is running at "
            "http://localhost:11434.")
    if "Timeout" in name or "timed out" in error.lower():
        return (
            "Ollama request timed out. "
            "Try again or check your model performance."
        )
    if "404" in error or "model" in error.lower():
        return (
            "The Ollama model could not be found. "
            f"Check that {configured_model_name()} is installed."
        )
    return f"Workflow failed: {error}"

def report_file_name(topic: str) -> str:
    slug = "".join(character.lower() if character.isalnum() else "-" for character in topic)
    while "--" in slug:
        slug = slug.replace("--", "-")
    slug = slug[:50].strip("-")
    return f"{slug or 'research-report'}.md"

def show_intro():
    st.title("AI Research & Report Generator")
    st.write("""Generate structured educational research reports using a multi-agent AI workflow powered by LangGraph and Ollama.""")
    st.info("""**How it works**
        1. Research Planning
        2. Report Writing
        3. AI Quality Review
        4. Human Approval
        5. Final Report Generation
    """)
    st.warning("""
        This application generates reports using the
        model's general knowledge. It does not search
        the web or retrieve academic papers. Verify
        important claims before using the report.
    """)
    st.caption(f"LLM Provider: Ollama | Model: {configured_model_name()}")

def show_progress(current_stage: str, finished: bool,):
    st.subheader("Workflow Progress")
    current_index = ( STAGE_ORDER.index(current_stage) if current_stage in STAGE_ORDER else -1)
    if finished:
        current_index = len(STAGE_ORDER)
    columns = st.columns(len(STAGE_ORDER))
    for index, (column, label) in enumerate(zip(columns, STAGE_ORDER)):
        with column:
            if index < current_index:
                st.success(label)
            elif index == current_index:
                st.info(label)
            else:
                st.write(label)
    if st.session_state.activity_log:
        path = " → ".join(st.session_state.activity_log)
        st.caption(f"Steps completed: {path}")

def show_research_plan(workflow_state: dict):
    subtopics = workflow_state.get("research_plan") or []
    if not subtopics:
        return
    st.subheader("Research Plan")
    for index, subtopic in enumerate( subtopics, start=1,):
        st.write(f"{index}. {subtopic}")

def show_review(workflow_state: dict):
    score = int(workflow_state.get("quality_score") or 0)
    if score <= 0:
        return
    approved = bool(workflow_state.get("is_quality_approved"))
    revision_count = int(workflow_state.get("revision_count") or 0)
    st.subheader("AI Quality Review")
    col1, col2, col3 = st.columns(3)
    col1.metric( "Quality Score", f"{score}/10",)
    col2.metric("AI Review", "Passed" if approved else "Needs Work",)
    col3.metric( "Revision Count", revision_count,)
    if approved:
        st.success(
            f"Quality threshold of "
            f"{QUALITY_APPROVAL_THRESHOLD}/10 achieved."
        )
    elif revision_count >= MAX_REVISIONS:
        st.warning(
            "Maximum automatic revisions reached. "
            "You can now approve or request changes."
        )
    else:
        st.warning("The report needs further improvement.")
    st.write("AI Reviewer Feedback")
    st.info(workflow_state.get("review_feedback", ""))
    human_feedback = str(workflow_state.get("human_feedback", "")).strip()
    if human_feedback:
        st.write("Latest Human Feedback")
        st.write(human_feedback)

def show_topic_form():
    st.subheader("Start New Research")
    with st.form("start_form"):
        topic = st.text_area(
            "Enter your research topic",
            placeholder=(
                "Example: Impact of Generative AI "
                "on the Education Industry"
            ),
            height=120,
        )
        started = st.form_submit_button("Start Research", type="primary",)
    if not started:
        return
    if not topic.strip():
        st.warning("Please enter a research topic.")
        return
    try:
        start_research(topic)
    except Exception as exc:
        st.session_state.status = "error"
        st.session_state.error_message = (friendly_error(exc))
    st.rerun()

def show_human_review(workflow_state: dict):
    st.subheader("Human Review")
    if st.session_state.pause_message:
        st.write(st.session_state.pause_message)
    st.markdown("---")
    st.write("### Current Research Draft")
    st.markdown(workflow_state.get("draft_report", ""))
    st.markdown("---")
    st.write("Approve the report or request specific revisions.")
    with st.form("review_form"):
        feedback = st.text_area(
            "Revision Feedback",
            placeholder=(
                "Example: Add more practical examples "
                "and improve the conclusion."
            ),
            height=140,
        )
        col1, col2 = st.columns(2)
        with col1:
            approve = st.form_submit_button( "Approve Report", type="primary",)
        with col2:
            revise = st.form_submit_button("Request Revision",)
    if not approve and not revise:
        return
    if revise and not feedback.strip():
        st.warning("Please describe what should be changed.")
        return
    try:
        if approve:
            resume_research(approved=True, feedback="",)
        else:
            resume_research(approved=False, feedback=feedback.strip(),)
    except Exception as exc:
        st.session_state.status = "error"
        st.session_state.error_message = (friendly_error(exc))
    st.rerun()

def show_final_report(workflow_state: dict):
    final_report = workflow_state.get("final_report", "")
    if not str(final_report).strip():
        st.error("Final report is empty. Please restart.")
        return
    topic = (workflow_state.get("topic") or st.session_state.topic)
    revision_count = int(workflow_state.get("revision_count") or 0)
    st.subheader("Final Research Report")
    st.success("Research report approved and generated successfully.")
    col1, col2 = st.columns(2)
    col1.metric("Total Revisions", revision_count,)
    col2.metric("Final Status", "Approved",)
    st.download_button(
        label="Download Report (.md)",
        data=final_report,
        file_name=report_file_name(topic),
        mime="text/markdown",
        type="primary",
    )
    st.markdown("---")
    st.markdown(final_report)

def show_error():
    st.error(st.session_state.error_message or "Something went wrong.")
    if st.button("Start Over"):
        reset_workflow()
        st.rerun()

def main():
    load_project_env()
    init_session_state()
    show_intro()
    status = st.session_state.status
    finished = status == "complete"
    show_progress(
        st.session_state.current_stage,
        finished,
    )
    if status == "idle":
        show_topic_form()
        return
    if status == "error":
        show_error()
        return
    workflow_state = st.session_state.workflow_state
    show_research_plan(workflow_state)
    show_review(workflow_state)
    if status == "human_review":
        show_human_review(workflow_state)
    elif status == "complete":
        show_final_report(workflow_state)
    st.markdown("---")
    if st.button("Start New Research"):
        reset_workflow()
        st.rerun()

if __name__ == "__main__":
    main()