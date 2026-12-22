"""The only file that talks to the web search API."""


def search_web(query: str, max_results: int = 5) -> list[dict]:
    """Search the web and return results with a title, URL and page text."""
    raise NotImplementedError("Roadmap step 1: connect a search API")
