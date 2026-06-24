#CLI entry point to run the LangGraph


import argparse
import json
import os
import sys
from pathlib import Path
from unittest import result

from app.graph import app, build_graph
from app.schemas import GraphState, UserProfile, JobDescription


"""
CLI entry point for the CV tailoring agent.

Usage:
    python -m app.main                          # uses data/ defaults
    python -m app.main --cv data/my_cv.json --jd data/job_description.txt
    python -m app.main --output output/tailored_cv.txt
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Tailor a CV to a job description using a local LLM."
    )
    parser.add_argument(
        "--cv",
        type=str,
        default="data/my_cv.json",
        help="Path to CV JSON file (default: data/my_cv.json)",
    )
    parser.add_argument(
        "--jd",
        type=str,
        default="data/job_description.txt",
        help="Path to job description text file (default: data/job_description.txt)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Optional path to save the tailored CV (e.g. output/tailored_cv.txt)",
    )
    return parser.parse_args()


def load_inputs(cv_path: str, jd_path: str) -> GraphState:
    """Load CV and JD from disk and return an initial GraphState."""
    if not os.path.exists(cv_path):
        print(f"[ERROR] CV file not found: {cv_path}")
        sys.exit(1)
    if not os.path.exists(jd_path):
        print(f"[ERROR] Job description file not found: {jd_path}")
        sys.exit(1)

    with open(cv_path, "r") as f:
        cv_data = json.load(f)

    with open(jd_path, "r") as f:
        jd_raw = f.read()

    return GraphState(
        user_profile=UserProfile(**cv_data),
        job_description=JobDescription(raw_text=jd_raw),
    )


def save_output(text: str, output_path: str) -> None:
    """Save the tailored CV text to a file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"\n[✓] Tailored CV saved to: {output_path}")


def main():
    args = parse_args()

    try:
        print(f"[→] Loading CV from:              {args.cv}")
        print(f"[→] Loading job description from: {args.jd}")

        graph = build_graph()

        print("[→] Running CV tailoring graph...")

        state = load_inputs(args.cv, args.jd)

        result = graph.invoke(state)

        if result.get("error"):
            raise RuntimeError(result["error"])

        if not result.get("final_cv_text"):
            raise RuntimeError("Graph completed but no final_cv_text was produced")

        save_output(result["final_cv_text"], args.output)

        print(f"[✓] Completed successfully")
        print(f"[✓] Output written to: {args.output}")

    except Exception as e:
        print(f"\n[✗] Pipeline failed: {e}")

        # optional debug mode
        if getattr(args, "debug", False):
            raise

        sys.exit(1)


if __name__ == "__main__":
    main()