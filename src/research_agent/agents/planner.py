"""Planner: splits the user's question into 3-4 smaller ones."""

from pydantic import BaseModel, Field

from research_agent.llm import ask_json
from research_agent.models import Plan

PROMPT = """Split this question into 3 or 4 smaller questions that together answer it.
Each one must make sense on its own, because a different researcher will search
the web for it without seeing the others. Do not let them overlap.

Question: {question}

Example JSON output:
{{"sub_questions": ["What does an electric bus cost to buy?", "..."]}}"""


class PlannerReply(BaseModel):
    """What we ask the model for. It doesn't need to repeat the question."""

    sub_questions: list[str] = Field(min_length=1, max_length=4)


def plan(question: str) -> Plan:
    reply = ask_json(PROMPT.format(question=question), PlannerReply)
    return Plan(question=question, sub_questions=reply.sub_questions)
