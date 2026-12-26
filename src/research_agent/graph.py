"""Connects the agents into one workflow with LangGraph.

    planner -> researcher -> writer

LangGraph has three ideas:
- State: a shared dictionary that travels through the workflow.
- Nodes: functions that read the state and return the parts they changed.
- Edges: which node runs next.

Step 3 adds the citation checker, and step 4 runs the researchers in parallel.
"""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from research_agent.agents.planner import plan
from research_agent.agents.researcher import research
from research_agent.agents.writer import write
from research_agent.models import Note, Report


class State(TypedDict, total=False):
    question: str
    sub_questions: list[str]
    notes: list[Note]
    report: Report


def planner_node(state: State) -> State:
    print("Planner: splitting the question")
    return {"sub_questions": plan(state["question"]).sub_questions}


def researcher_node(state: State) -> State:
    notes = []
    for sub_question in state["sub_questions"]:
        print(f"Researcher: {sub_question}")
        for note in research(sub_question):
            # Each researcher numbers from 1, so give every note a unique id.
            notes.append(note.model_copy(update={"id": len(notes) + 1}))
    return {"notes": notes}


def writer_node(state: State) -> State:
    print(f"Writer: using {len(state['notes'])} notes\n")
    return {"report": write(state["question"], state["notes"])}


def build_graph():
    graph = StateGraph(State)
    graph.add_node("planner", planner_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("writer", writer_node)

    graph.add_edge(START, "planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "writer")
    graph.add_edge("writer", END)
    return graph.compile()


def run(question: str) -> State:
    """Answer a question. The result holds the report and the notes behind it."""
    return build_graph().invoke({"question": question})
