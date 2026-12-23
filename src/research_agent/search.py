"""The only file that talks to the web search API (Tavily)."""

import os

from dotenv import load_dotenv
from tavily import TavilyClient


def search_web(query: str, max_results: int = 5) -> list[dict]:
    """Search the web and return results with a title, URL and text extract."""
    load_dotenv()
    api_key = os.getenv("SEARCH_API_KEY")
    if not api_key:
        raise RuntimeError("SEARCH_API_KEY is missing. Add it to your .env file.")

    response = TavilyClient(api_key=api_key).search(
        query,
        max_results=max_results,
        search_depth="basic",  # 1 credit per search. "advanced" costs 2.
    )
    return [
        {"title": r["title"], "url": r["url"], "text": r["content"]}
        for r in response["results"]
    ]
