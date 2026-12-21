
from src.tools.web_search import search_web


def research_node(state: dict) -> dict:
    """
    Execute one research task using Tavily.
    """

    task = state["task"]

    print(f"\n[Research] Working on: {task}")

    results = search_web(
        query=task,
        max_results=3
    )

    print(
        f"[Research] Found {len(results)} results."
    )

    research_results = []

    for item in results:
        research_results.append({
            "task": task,
            "title": item["title"],
            "url": item["url"],
            "content": item["content"],
            "score": item["score"]
        })

    return {
        "research_results": research_results
    }

# before search_web(original_query) 
# after search_web(research_task)
# each node should only handle one research task at a time, 
# and the results should be returned in a structured format.