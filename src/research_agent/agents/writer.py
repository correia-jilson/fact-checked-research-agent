"""Writer: turns the notes into a report where every claim has a citation."""

from pydantic import BaseModel

from research_agent.llm import ask_json
from research_agent.models import Claim, Note, Report

PROMPT = """Write a short report that answers the question, using only these notes.
Write it as 4 to 8 claims in a logical order. Each claim is one or two sentences
and lists the ids of the notes it comes from. Start with the most direct answer
the notes support. If notes disagree, say so. Do not add facts of your own.

Question: {question}

Notes:
{notes}

Example JSON output:
{{"claims": [{{"text": "Electric buses cost more to buy.", "note_ids": [1, 3]}}]}}"""


class WriterReply(BaseModel):
    claims: list[Claim]


def write(question: str, notes: list[Note]) -> Report:
    if not notes:
        return Report(question=question, claims=[])

    listed = "\n".join(f"[{note.id}] {note.fact}" for note in notes)
    reply = ask_json(PROMPT.format(question=question, notes=listed), WriterReply)

    known_ids = {note.id for note in notes}
    claims = []
    for claim in reply.claims:
        note_ids = [note_id for note_id in claim.note_ids if note_id in known_ids]
        if note_ids:  # Drop claims that cite only notes that don't exist.
            claims.append(Claim(text=claim.text, note_ids=note_ids))
    return Report(question=question, claims=claims)
