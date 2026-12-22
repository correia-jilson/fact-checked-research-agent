"""The only file that talks to the LLM provider.

Agents call `ask()` and never import a provider's library themselves, so
switching providers means changing this file alone.
"""


def ask(prompt: str) -> str:
    """Send a prompt to the LLM and return its answer."""
    raise NotImplementedError("Roadmap step 1: choose an LLM provider")
