"""Tests the multi-agent workflow with a fake LLM and fake search (no API key)."""

import json
from types import SimpleNamespace

import pytest

from research_agent import llm
from research_agent.__main__ import format_report
from research_agent.agents import planner, researcher, writer
from research_agent.graph import run
from research_agent.models import Note

RESULTS = [{"title": "Bus costs", "url": "https://example.com/a", "text": "Costs fell."}]


def fake_llm(monkeypatch, *replies):
    """Make the LLM give these replies in order. Returns the messages it was sent."""
    remaining = iter(replies)
    sent = []

    def chat(messages, json_mode=False):
        sent.append(list(messages))
        reply = next(remaining)
        return SimpleNamespace(
            content=reply if isinstance(reply, str) else json.dumps(reply)
        )

    monkeypatch.setattr(llm, "chat", chat)
    return sent


def note(note_id=1, url="https://example.com/a"):
    return Note(
        id=note_id, sub_question="q", fact="f", source_url=url, source_text="t"
    )


def test_invalid_json_is_sent_back_to_be_fixed(monkeypatch):
    sent = fake_llm(monkeypatch, "   ", {"sub_questions": ["a"]})
    assert planner.plan("Q").sub_questions == ["a"]
    assert "not valid" in sent[1][-1]["content"]


def test_invalid_json_does_not_retry_forever(monkeypatch):
    fake_llm(monkeypatch, *["not json"] * llm.MAX_JSON_ATTEMPTS)
    with pytest.raises(RuntimeError):
        planner.plan("Q")


def test_researcher_copies_the_source_and_skips_invented_ones(monkeypatch):
    monkeypatch.setattr(researcher, "search_web", lambda q: RESULTS)
    facts = [{"fact": "real", "source_number": 1}, {"fact": "fake", "source_number": 9}]
    fake_llm(monkeypatch, {"facts": facts})

    notes = researcher.research("q")
    assert [n.fact for n in notes] == ["real"]
    assert notes[0].source_url == "https://example.com/a"
    assert notes[0].source_text == "Costs fell."


def test_writer_drops_claims_that_cite_missing_notes(monkeypatch):
    claims = [{"text": "good", "note_ids": [1, 99]}, {"text": "bad", "note_ids": [99]}]
    fake_llm(monkeypatch, {"claims": claims})

    report = writer.write("Q", [note(1)])
    assert [(c.text, c.note_ids) for c in report.claims] == [("good", [1])]


def test_full_workflow_gives_every_note_a_unique_id(monkeypatch):
    monkeypatch.setattr(researcher, "search_web", lambda q: RESULTS)
    fact = {"facts": [{"fact": "f", "source_number": 1}]}
    fake_llm(
        monkeypatch,
        {"sub_questions": ["a", "b"]},
        fact,
        fact,
        {"claims": [{"text": "Costs fell.", "note_ids": [1, 2]}]},
    )

    result = run("Q")
    assert [n.id for n in result["notes"]] == [1, 2]
    text = format_report(result["report"], result["notes"])
    assert "- Costs fell. [1]\n" in text  # Same link twice becomes one source.
    assert text.count("https://example.com/a") == 1


def test_no_search_results_gives_a_clear_message(monkeypatch):
    monkeypatch.setattr(researcher, "search_web", lambda q: [])
    fake_llm(monkeypatch, {"sub_questions": ["a"]})
    result = run("Q")
    assert "No sourced facts" in format_report(result["report"], result["notes"])
