"""Runs the multi-agent workflow from the terminal:

python -m research_agent "Your question here"
"""

import sys

from research_agent.graph import run
from research_agent.models import Note, Report


def format_report(report: Report, notes: list[Note]) -> str:
    """Turn the report into text, with a numbered source list at the end."""
    if not report.claims:
        return "No sourced facts were found for this question."

    urls = {note.id: note.source_url for note in notes}
    sources: list[str] = []  # Each link is listed once, in order of first use.
    lines = [report.question, ""]
    for claim in report.claims:
        numbers = []
        for note_id in claim.note_ids:
            url = urls[note_id]
            if url not in sources:
                sources.append(url)
            number = sources.index(url) + 1
            if number not in numbers:
                numbers.append(number)
        lines.append(f"- {claim.text} " + "".join(f"[{n}]" for n in numbers))

    lines += ["", "Sources:"]
    lines += [f"[{number}] {url}" for number, url in enumerate(sources, start=1)]
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('Usage: python -m research_agent "Your question"')
    result = run(sys.argv[1])
    print(format_report(result["report"], result["notes"]))
