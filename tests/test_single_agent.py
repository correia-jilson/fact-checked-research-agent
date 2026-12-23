"""Tests the agent loop with a fake LLM and fake search, so no API key is needed."""

from types import SimpleNamespace

from research_agent import single_agent


def tool_request(arguments='{"query": "electric bus cost"}'):
    """A fake model message that asks for one search."""
    function = SimpleNamespace(name="search_web", arguments=arguments)
    return SimpleNamespace(
        content=None, tool_calls=[SimpleNamespace(id="call_1", function=function)]
    )


def text_reply(text):
    """A fake model message that gives a final answer."""
    return SimpleNamespace(content=text, tool_calls=None)


def test_agent_searches_then_answers(monkeypatch):
    replies = iter([tool_request(), text_reply("Final answer")])
    queries = []
    monkeypatch.setattr(single_agent, "chat", lambda messages, tools: next(replies))
    monkeypatch.setattr(single_agent, "search_web", lambda q: queries.append(q) or [])

    assert single_agent.answer("Are electric buses cheaper?") == "Final answer"
    assert queries == ["electric bus cost"]


def test_agent_always_stops(monkeypatch):
    """A model that asks for searches forever must not loop forever."""
    queries = []
    monkeypatch.setattr(single_agent, "chat", lambda messages, tools: tool_request())
    monkeypatch.setattr(single_agent, "search_web", lambda q: queries.append(q) or [])

    assert single_agent.answer("Q").startswith("Stopped")
    assert len(queries) == single_agent.MAX_SEARCHES


def test_bad_arguments_are_reported_to_the_model():
    call = tool_request(arguments="not json").tool_calls[0]
    assert single_agent.run_tool(call).startswith("Error")
