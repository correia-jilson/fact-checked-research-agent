"""Connects the agents into one workflow.

planner -> researchers -> writer -> citation checker
                            ^              |
                            +-- unsupported claims (at most MAX_REVISIONS times)
"""

from research_agent.models import Verdict

MAX_REVISIONS = 2  # Stops the writer and checker from looping forever.


def run(question: str) -> list[Verdict]:
    """Answer a question. Returns every final claim with its verdict."""
    raise NotImplementedError("Roadmap step 2: build the LangGraph workflow")
