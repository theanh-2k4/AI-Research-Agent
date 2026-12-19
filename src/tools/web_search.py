
import os
from tavily import TavilyClient

from dotenv import load_dotenv

load_dotenv()


def get_search_client():
    """
    Initialize Tavily Search Client.
    """

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError(
            "TAVILY_API_KEY is missing. Check your .env file."
        )

    return TavilyClient(api_key=api_key)


def search_web(
    query: str,
    max_results: int = 5
) -> list[dict]:
    """
    Search the web and return normalized search results.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not 1 <= max_results <= 10:
        raise ValueError("max_results must be between 1 and 10.")

    client = get_search_client()

    response = client.search(
        query=query,
        search_depth="basic",
        max_results=max_results,
        include_answer=False
    )

    results = []

    for item in response.get("results", []):
        results.append({
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "content": item.get("content", ""),
            "score": item.get("score", 0.0)
        })

    return results

#search_web function is designed to perform web searches using the Tavily API, 
# returning structured results while handling potential errors and validating input 
# parameters.
# {
#     "title": "AI Engineer Job Market...",
#     "url": "https://example.com/article",
#     "content": "Information about AI jobs...",
#     "score": 0.95
# }