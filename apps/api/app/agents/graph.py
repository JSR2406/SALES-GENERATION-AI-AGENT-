"""Legacy entry point delegates to the sole bounded dry-run workflow."""

from app.agents.workflow import create_workflow


def build_graph():
    return create_workflow()
