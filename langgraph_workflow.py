from typing import TypedDict

from langgraph.graph import END, StateGraph

from agents.plan_agent import plan_agent
from agents.reflection_agent import reflect_agent, should_retry
from agents.tool_agent import tool_agent


class AgentState(TypedDict, total=False):
    user_query: str
    tasks: list
    round: int


def build_graph():
    builder = StateGraph(AgentState)

    # Add nodes
    builder.add_node("planner", plan_agent)
    builder.add_node("executor", tool_agent)
    builder.add_node("reflector", reflect_agent)

    # Define flow: plan, execute, reflect, then retry rewritten tasks once
    builder.set_entry_point("planner")
    builder.add_edge("planner", "executor")
    builder.add_edge("executor", "reflector")
    builder.add_conditional_edges("reflector", should_retry, {"executor": "executor", "end": END})

    return builder.compile()


def run_workflow(query: str):
    return build_graph().invoke({"user_query": query})
