"""Checks the rules in models.py. These run without any API key."""

import pytest
from pydantic import ValidationError

from research_agent.models import Claim, Plan


def test_claim_without_a_citation_is_rejected():
    with pytest.raises(ValidationError):
        Claim(text="Maintenance costs are 30% lower.", note_ids=[])


def test_claim_with_a_citation_is_accepted():
    claim = Claim(text="Maintenance costs are 30% lower.", note_ids=[1])
    assert claim.note_ids == [1]


def test_plan_allows_at_most_four_sub_questions():
    with pytest.raises(ValidationError):
        Plan(question="Q", sub_questions=["a", "b", "c", "d", "e"])
