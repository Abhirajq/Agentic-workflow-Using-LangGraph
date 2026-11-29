import re
import uuid

from langchain_core.prompts import ChatPromptTemplate

from agents import llm

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a planning agent. Break down the user's query into atomic sub-tasks for another agent to solve. "
               "Write one sub-task per line."),
    ("human", "{query}"),
])

# List markers at the start of a line: "1. ", "2) ", "- ", "* ", "• "
_LIST_MARKER = re.compile(r"^\s*(?:\d+[.)]|[-*•])\s*")


def plan_agent(state):
    response = (prompt | llm.get_llm()).invoke({"query": state["user_query"]})

    tasks = []
    for line in response.content.strip().splitlines():
        description = _LIST_MARKER.sub("", line).strip()
        if description:
            tasks.append({
                "id": uuid.uuid4().hex[:8],
                "step": len(tasks) + 1,
                "description": description,
                "status": "pending",
                "result": None,
            })

    return {"tasks": tasks, "round": 0}
