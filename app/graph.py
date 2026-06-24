#the core LangGraph State, Nodes, Edge routing etc.
#Entry point for the LangGraph 
#load the data -> parse the job description -> match the skills -> tailor the summary -> tailor the experience -> tailor the projects -> assemble the cover letter -> output the cover letter

import json
from langgraph.graph import StateGraph, END

"""
Core LangGraph graph: nodes, edges, and compiled graph.

Flow:
  load_data → parse_job_description → match_skills
            → tailor_summary → tailor_experience
            → tailor_projects → assemble_cv → END
"""

from app.schemas import GraphState, UserProfile, JobDescription
from app.llm import llm
from app.prompts import (
    parse_job_description_prompt,
    match_skills_prompt,
    tailor_summary_prompt,
    tailor_experience_prompt,
    tailor_projects_prompt,
    assemble_cv_prompt,
)


# ── Helpers ──────────────────────────────────────────────────────────────────

import re

def _strip_think_tags(text: str) -> str:
    """To Remove <think>...</think> from qwen
    utilises pattern matching with regex to remove anything in between the thinks with *?"""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()

def _invoke_json(prompt: str) -> dict:
    """Call the LLM and parse the response as JSON. Returns parsed dict or raises."""
    response = llm.invoke(prompt)

    text = _strip_think_tags(response.content.strip())

    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]

    parsed = json.loads(text.strip())

    # qwen sometimes returns bare arrays
    if isinstance(parsed, list):
        return parsed

    return {}


def _invoke_text(prompt: str) -> str:
    """Call the LLM and return plain text response."""
    response = llm.invoke(prompt)
    return response.content.strip()


# ── Nodes ─────────────────────────────────────────────────────────────────────

def load_data(state: GraphState) -> GraphState:
    """
    Loads my_cv.json and job_description.txt from disk.
    Call this node first — it populates user_profile and job_description.
    In practice main.py passes these in already; this node is a safety net.
    """
    import os

    if state.user_profile is None:
        cv_path = os.path.join("data", "my_cv.json")
        with open(cv_path, "r") as f:
            cv_data = json.load(f)
        state = state.model_copy(update={"user_profile": UserProfile(**cv_data)})

    if state.job_description is None:
        jd_path = os.path.join("data", "job_description.txt")
        with open(jd_path, "r") as f:
            raw = f.read()
        state = state.model_copy(update={"job_description": JobDescription(raw_text=raw)})

    return state


def parse_job_description(state: GraphState) -> GraphState:
    """Extract required skills, desirable skills and responsibilities from the raw JD."""
    try:
        prompt = parse_job_description_prompt(state.job_description.raw_text)
        parsed = _invoke_json(prompt)
        updated_jd = state.job_description.model_copy(update={
            "required_skills": parsed.get("required_skills", []),
            "desirable_skills": parsed.get("desirable_skills", []),
            "key_responsibilities": parsed.get("key_responsibilities", []),
        })
        def ensure_list(value):
            if isinstance(value, list):
                return value
            return []
        return state.model_copy(update={"job_description": updated_jd})
    except Exception as e:
        return state.model_copy(update={"error": f"parse_job_description failed: {e}"})


def match_skills(state: GraphState) -> GraphState:
    """Find which of Tom's skills match the JD requirements."""
    try:
        prompt = match_skills_prompt(
            cv_skills=state.user_profile.skills,
            required=state.job_description.required_skills or [],
            desirable=state.job_description.desirable_skills or [],
        )
        parsed = _invoke_json(prompt)
        def ensure_list(value):
            if isinstance(value, list):
                return value
            return []
        return state.model_copy(update={
            "matched_skills": parsed.get(
                "matched_skills",
                parsed.get("items", [])
            )
        })
    except Exception as e:
        return state.model_copy(update={"error": f"match_skills failed: {e}"})


def tailor_summary(state: GraphState) -> GraphState:
    """Rewrite Tom's professional summary to target this role."""
    try:
        prompt = tailor_summary_prompt(
            original_summary=state.user_profile.summary,
            job_raw=state.job_description.raw_text,
            matched_skills=state.matched_skills or [],
            responsibilities=state.job_description.key_responsibilities or [],
        )
        summary = _invoke_text(prompt)
        def ensure_list(value):
            if isinstance(value, list):
                return value
            return []
        return state.model_copy(update={"tailored_summary": summary})
    except Exception as e:
        return state.model_copy(update={"error": f"tailor_summary failed: {e}"})


def tailor_experience(state: GraphState) -> GraphState:
    """Rewrite experience bullet points to emphasise JD-relevant achievements."""
    try:
        experience_dicts = [
            exp.model_dump() if hasattr(exp, "model_dump") else exp
            for exp in state.user_profile.experience
        ]
        prompt = tailor_experience_prompt(
            experience=experience_dicts,
            job_raw=state.job_description.raw_text,
            matched_skills=state.matched_skills or [],
            responsibilities=state.job_description.key_responsibilities or [],
        )
        parsed = _invoke_json(prompt)
        def ensure_list(value):
            if isinstance(value, list):
                return value
            return []
        return state.model_copy(update={"tailored_experience": parsed.get("tailored_experience", [])})
    except Exception as e:
        return state.model_copy(update={"error": f"tailor_experience failed: {e}"})


def tailor_projects(state: GraphState) -> GraphState:
    """Rewrite academic project descriptions to highlight relevant technical skills."""
    try:
        project_dicts = [
            proj.model_dump() if hasattr(proj, "model_dump") else proj
            for proj in state.user_profile.academic_projects
        ]
        prompt = tailor_projects_prompt(
            projects=project_dicts,
            job_raw=state.job_description.raw_text,
            matched_skills=state.matched_skills or [],
        )
        parsed = _invoke_json(prompt)
        def ensure_list(value):
            if isinstance(value, list):
                return value
            return []

        return state.model_copy(update={"tailored_projects": parsed.get("tailored_projects", [])})
    except Exception as e:
        return state.model_copy(update={"error": f"tailor_projects failed: {e}"})


def assemble_cv(state: GraphState) -> GraphState:
    """Assemble all tailored sections into a final CV text."""
    try:
        prompt = assemble_cv_prompt({
            "user_profile": (
                state.user_profile.model_dump()
                if hasattr(state.user_profile, "model_dump")
                else state.user_profile
            ),
            "tailored_summary": state.tailored_summary,
            "tailored_experience": state.tailored_experience,
            "tailored_projects": state.tailored_projects,
        })

        final_cv = _invoke_text(prompt)

        return state.model_copy(update={
            "final_cv_text": final_cv
        })

    except Exception as e:
        return state.model_copy(update={
            "error": f"assemble_cv failed: {e}"
        })


# ── Edge routing ──────────────────────────────────────────────────────────────

def route_on_error(state: GraphState) -> str:
    """After any node, check if an error was set. If so, go to END early."""
    if state.error:
        return "error"
    return "ok"


# ── Graph compilation ─────────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    graph = StateGraph(GraphState)

    # Register nodes
    graph.add_node("load_data", load_data)
    graph.add_node("parse_job_description", parse_job_description)
    graph.add_node("match_skills", match_skills)
    graph.add_node("tailor_summary", tailor_summary)
    graph.add_node("tailor_experience", tailor_experience)
    graph.add_node("tailor_projects", tailor_projects)
    graph.add_node("assemble_cv", assemble_cv)

    # Entry point
    graph.set_entry_point("load_data")

    # Conditional edges — bail out on error, otherwise continue
    nodes_in_order = [
        ("load_data", "parse_job_description"),
        ("parse_job_description", "match_skills"),
        ("match_skills", "tailor_summary"),
        ("tailor_summary", "tailor_experience"),
        ("tailor_experience", "tailor_projects"),
        ("tailor_projects", "assemble_cv"),
    ]

    for current, next_node in nodes_in_order:
        graph.add_conditional_edges(
            current,
            route_on_error,
            {"ok": next_node, "error": END},
        )

    graph.add_edge("assemble_cv", END)

    return graph.compile()


# Compiled graph — import this in main.py
app = build_graph()