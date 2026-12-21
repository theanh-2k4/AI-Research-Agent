


import operator

from typing import TypedDict, Annotated

from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

from src.agents.planner import create_research_plan
from src.nodes.research import research_node
from src.nodes.synthesis import synthesis_node


class AgentState(TypedDict):
    query: str
    research_tasks: list[str]

    research_results: Annotated[
        list[dict],
        operator.add
    ]

    selected_sources: list[dict]
    answer: str


class ResearchTaskState(TypedDict):
    task: str


def planning_node(state: AgentState) -> dict:
    """
    Create research tasks from user query.
    """

    print("\n[Planner] Creating research plan...")

    tasks = create_research_plan(state["query"])

    print(f"[Planner] Created {len(tasks)} research tasks.")

    for index, task in enumerate(tasks, start=1):
        print(f"  {index}. {task}")

    return {
        "research_tasks": tasks
    }


def dispatch_research(state: AgentState):
    """
    Dispatch research tasks in parallel.
    """

    return [
        Send(
            "research",
            {"task": task}
        )
        for task in state["research_tasks"]
    ]


def build_agent():
    """
    Build multi-step research workflow.
    """

    workflow = StateGraph(AgentState)

    workflow.add_node("planner", planning_node)
    workflow.add_node("research", research_node)
    workflow.add_node("synthesis", synthesis_node)

    workflow.add_edge(START, "planner")

    workflow.add_conditional_edges(
        "planner",
        dispatch_research,
        ["research"]
    )

    workflow.add_edge("research", "synthesis")
    workflow.add_edge("synthesis", END)

    return workflow.compile()


def run_agent(query: str) -> dict:
    """
    Execute the multi-step research agent.
    """

    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    agent = build_agent()

    result = agent.invoke({
        "query": query.strip(),
        "research_tasks": [],
        "research_results": [],
        "selected_sources": [],
        "answer": ""
    })

    return {
        "answer": result["answer"],
        "research_tasks": result["research_tasks"],
        "sources": result["selected_sources"]
    }



# graph.py module defines a Web Search Agent that performs web searches using the Tavily API 
# and analyzes the results using the Groq LLM. It constructs a workflow with two main nodes:
# one for searching the web and another for analyzing the search results. The agent ensures 
# that queries are valid and handles errors appropriately.

# search_node function performs the web search and returns the results 
# llm_node function analyzes the search results and generates a structured answer 
# based on the retrieved information.


# planning_node function creates research tasks from the user query 
# dispatch_research function dispatches research tasks in parallel
# send function sends research tasks to the research node for processing
# operator.add is used to combine research results from multiple tasks into a single list in the AgentState.
# synthesis_node function combines research results into a structured answer, 
# ensuring that the final report is comprehensive and well-organized.


