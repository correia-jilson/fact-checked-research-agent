"""Writer: turns notes into a cited report, and fixes claims the checker rejects."""

from research_agent.models import Note, Report, Verdict


def write(
    question: str,
    notes: list[Note],
    rejected: list[Verdict] | None = None,
) -> Report:
    """Write a report. On a revision, `rejected` holds the claims to fix."""
    raise NotImplementedError("Roadmap step 2")
