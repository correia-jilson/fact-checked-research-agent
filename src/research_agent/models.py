"""The data that agents pass to each other.

Each agent takes some of these objects and returns others. Pydantic checks the
fields, so a badly formed LLM answer fails here with a clear error instead of
causing a confusing bug later.
"""

from pydantic import BaseModel, Field


class Plan(BaseModel):
    """Planner output: the user's question split into smaller ones."""

    question: str
    sub_questions: list[str] = Field(min_length=1, max_length=4)


class Note(BaseModel):
    """Researcher output: one fact and the source text it came from."""

    id: int
    sub_question: str
    fact: str
    source_url: str
    source_text: str  # The checker compares claims with this text.


class Claim(BaseModel):
    """One statement in the report, and the notes it cites."""

    text: str
    note_ids: list[int] = Field(min_length=1)  # Every claim needs a citation.


class Report(BaseModel):
    """Writer output: a report made of cited claims."""

    question: str
    claims: list[Claim]


class Verdict(BaseModel):
    """Citation checker output: whether the sources back up one claim."""

    claim: Claim
    supported: bool
    reason: str
