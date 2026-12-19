
import json

from src.agents.llm_client import generate_response


def create_research_plan(query: str) -> list[str]:
    """
    Ask the LLM to divide a research topic
    into smaller research questions.
    """

    messages = [
        {
            "role": "system",
            "content": """
You are an expert research planner.

Your task is to divide a research topic
into 3 to 5 independent research questions.

Rules:
1. Each question must investigate a distinct aspect.
2. Questions must be specific and searchable on the web.
3. Avoid duplicate or overlapping questions.
4. Consider the location and time period
   mentioned in the original query.
5. Return ONLY valid JSON.
6. Use this exact JSON structure:

{
    "research_tasks": [
        "Research question 1",
        "Research question 2",
        "Research question 3"
    ]
}
"""
        },
        {
            "role": "user",
            "content": f"Research topic: {query}"
        }
    ]

    response = generate_response(messages)

    try:
        data = json.loads(response)
        tasks = data["research_tasks"]

    except (json.JSONDecodeError, KeyError, TypeError):
        raise ValueError(
            "The LLM returned an invalid research plan."
        )

    if not isinstance(tasks, list):
        raise ValueError("Research tasks must be a list.")

    tasks = [
        task.strip()
        for task in tasks
        if isinstance(task, str) and task.strip()
    ]

    if not 3 <= len(tasks) <= 5:
        raise ValueError(
            "The research plan must contain 3 to 5 tasks."
        )

    return tasks

# generate_response is a function that interacts with the LLM to generate a response based on the provided messages. 
# It is assumed to be defined in the `src.agents.llm_client` module.

# json.loads is used to parse the JSON response from the LLM, 
# and error handling is implemented to ensure that the response is valid and meets the specified criteria.

# data["research_tasks"] is expected to be a list of research questions, 
# which are validated for type and content before being returned.

# strict rules are enforced to ensure that the research plan is well-structured 
# and meets the requirements specified in the system message.