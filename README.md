# AI Research & Report Generator

An AI-powered research report generation system built using **LangGraph, LangChain, Ollama, and Streamlit**. The application uses a multi-agent workflow to plan research topics, generate structured reports, evaluate content quality, incorporate human feedback, and produce polished final reports.

## Overview

The AI Research & Report Generator automates the process of creating educational research reports through a structured multi-agent workflow.

Instead of relying on a single LLM response, the application divides the report-generation process into specialized stages. Each agent performs a specific responsibility, while LangGraph manages workflow execution, conditional routing, revisions, and human-in-the-loop approval.

The application uses **Ollama** to run a locally hosted language model, making AI-powered report generation possible without depending on a cloud-based LLM API.

## Key Features

- **AI Research Planning:** Automatically breaks a research topic into 5–7 structured subtopics.
- **AI Report Writing:** Generates detailed educational reports with Markdown headings, explanations, examples, and conclusions.
- **AI Quality Review:** Evaluates generated reports using a quality score from 1 to 10.
- **Automatic Revision Loop:** Sends reports back for improvement when the quality score is below the approval threshold.
- **Human-in-the-Loop:** Allows users to review, approve, or request specific changes to generated reports.
- **Context-Aware Revision:** Incorporates AI reviewer feedback and human feedback into subsequent drafts.
- **Final Report Generation:** Produces a polished report with an executive summary, introduction, research sections, key findings, and conclusion.
- **Local LLM Integration:** Uses Ollama to execute language models locally.
- **Report Export:** Allows users to download the final report in Markdown format.
- **Workflow Checkpointing:** Uses LangGraph MemorySaver to maintain workflow state across execution and human-review interruptions.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| LangGraph | Multi-agent workflow orchestration |
| LangChain | LLM integration and structured outputs |
| Ollama | Local LLM execution |
| Qwen 3.5 4B | Default language model |
| Streamlit | Interactive web interface |
| TypedDict | Structured workflow state |
| python-dotenv | Environment configuration |

## System Architecture

The application follows a sequential multi-agent workflow with conditional routing.

1. **Research Planning Agent:** Analyzes the user's topic and creates a research plan containing 5–7 subtopics.
2. **Research Writing Agent:** Generates the initial report based on the research plan.
3. **AI Review Agent:** Evaluates the report for completeness, relevance, structure, clarity, and overall quality.
4. **Revision Mechanism:** If the quality score is below 8/10, the report is sent back for improvement, with a maximum of three automatic writing iterations.
5. **Human Review Agent:** Presents the draft to the user for approval or revision requests.
6. **Final Report Agent:** Generates the polished final report after human approval.

## Workflow

Research Topic → Research Planning → Report Writing → AI Quality Review → Conditional Revision → Human Approval → Final Report


## Human-in-the-Loop Architecture

One of the important aspects of this project is human-in-the-loop integration.

The system does not automatically finalize a report just because the AI reviewer approves it. The user gets an opportunity to inspect the draft and decide whether it should be approved or revised.

This combines automated AI evaluation with human judgment to improve the quality-control process.
---

**Developed using Python, LangGraph, LangChain, Ollama, and Streamlit.**
