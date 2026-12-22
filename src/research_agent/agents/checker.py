"""Citation checker: compares each claim with the source text it cites."""

from research_agent.models import Note, Report, Verdict


def check(report: Report, notes: list[Note]) -> list[Verdict]:
    """Return one verdict per claim in the report."""
    raise NotImplementedError("Roadmap step 3")
