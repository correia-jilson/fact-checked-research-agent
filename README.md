# fact-checked-research-agent
# Project overview

## What we are building

A research assistant that checks its own work. You ask a question. A small team
of AI agents searches the web, writes a short cited report, and compares every
claim with its source before you see the result.

<img width="694" height="566" alt="image" src="https://github.com/user-attachments/assets/7cded440-9d66-4434-ad29-230be2dce456" />


## Why we are building it

AI-written reports often sound confident while citing sources that do not say
what the report claims. A reader has to open every link to find out, and most
people don't.

This project makes that check part of the process. A separate agent looks at each
claim, compares it with the cited text, and sends unsupported claims back to be
fixed.

It could help anyone who has to trust what they read before acting on it, such as
analysts, journalists and students.

### Learning goals

- Call an LLM from code and give it tools
- Pass structured data between agents
- Run agents in parallel
- Build a revision loop that always stops
- Measure whether the system works, instead of assuming it does

## How it flows

```mermaid
flowchart TD
    Q[User question] --> P[Planner]
    P --> R1[Researcher 1]
    P --> R2[Researcher 2]
    P --> R3[Researcher 3]
    R1 --> W[Writer]
    R2 --> W
    R3 --> W
    W --> C[Citation checker]
    C -->|unsupported claims, up to 2 revisions| W
    C -->|all supported, or limit reached| F[Final report]
```

| Step | Agent | Receives | Produces |
|---|---|---|---|
| 1 | Planner | The user's question | 3-4 smaller questions |
| 2 | Researchers | One smaller question each | Notes: a fact, its source link, and the source text behind it |
| 3 | Writer | All the notes | A short report with a citation for every claim |
| 4 | Citation checker | The report and the source text | A verdict and a reason for each claim |

If the checker finds unsupported claims, the writer corrects or removes them. This
happens at most twice, so the system cannot loop forever. Any claim still
unsupported after that is clearly marked in the final report.

### Example

The figures below are invented to show the flow.

1. **Question:** Are electric buses cheaper than diesel buses for cities?
2. **Planner:** splits it into purchase price, running costs, and battery replacement.
3. **Researchers:** one finds a source saying maintenance costs are 30% lower.
4. **Writer:** drafts "maintenance costs are 50% lower" and cites that source.
5. **Citation checker:** marks the claim unsupported, because the source says 30%.
6. **Writer:** corrects the figure.
7. **Citation checker:** approves it, and the report is delivered.

## Why more than one agent

- **Speed:** researchers work on separate questions at the same time.
- **Independent checking:** the checker judges the report against the sources,
  without having written it.

More agents also mean more cost and more ways to fail, so we will test whether the
checker earns its place.

## How we will know it works

We will write 15-20 test questions and run them with and without the citation
checker, then compare:

- **Supported claims:** the share of claims their cited source backs up
- **Cost:** tokens used per report
- **Time:** seconds per report

We will review a sample of the checker's verdicts by hand, because the checker can
be wrong too. Results will be published in the README, including any that are
disappointing.

## Planned tools

| Purpose | Tool |
|---|---|
| Language | Python |
| Agent workflow | LangGraph |
| Structured data | Pydantic |
| Web search | Tavily |
| Interface | Streamlit |
| LLM provider | DeepSeek |

## Roadmap

- [x] 1. A plain Python script: one LLM call that can use a search tool
- [x] 2. Planner, researcher and writer in LangGraph
- [ ] 3. Citation checker with a two-revision limit
- [ ] 4. Researchers running in parallel
- [ ] 5. Test questions and measured results
- [ ] 6. Streamlit interface, demo GIF and finished README

## Limits

- "Supported" means the source says it. It does not mean the source is right.
- Pages behind paywalls or logins cannot be read.
- It is a research aid, not a replacement for expert advice.

## Project structure

```
├── src/research_agent/
│   ├── models.py               Data the agents pass to each other
│   ├── llm.py                  The only file that calls the LLM
│   ├── search.py               The only file that calls web search
│   ├── single_agent.py         One agent with web search, used as the baseline
│   ├── __main__.py             Runs the workflow and prints the report
│   ├── graph.py                Connects the agents into a workflow
│   └── agents/
│       ├── planner.py          Splits the question
│       ├── researcher.py       Searches and takes notes
│       ├── writer.py           Writes the cited report
│       └── checker.py          Checks claims against sources
├── tests/                      Tests that need no API key
├── .env.example                Template for your API keys
└── pyproject.toml              Project settings and dependencies
```

## Setup

Requires Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

Copy `.env.example` to `.env`, add your DeepSeek and Tavily API keys, then run:

```bash
# The multi-agent workflow: planner, researcher and writer
python -m research_agent "Are electric buses cheaper than diesel buses for cities?"

# The single agent we compare it with
python -m research_agent.single_agent "Are electric buses cheaper than diesel buses for cities?"
```
