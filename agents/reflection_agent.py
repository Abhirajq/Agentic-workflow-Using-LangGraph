from langchain_core.prompts import ChatPromptTemplate

from agents import llm

# Execution rounds in total: the first attempt plus one retry of the revised tasks.
MAX_ROUNDS = 2

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a reflection agent. A sub-task failed or only produced a placeholder result. "
               "Rewrite it as one clearer sub-task that can be retried. Reply with the rewritten sub-task only."),
    ("human", "Task: {task}\nResult: {result}"),
])


def reflect_agent(state):
    """Ask the model to rewrite failed or placeholder tasks, while retries remain."""
    if state.get("round", 0) >= MAX_ROUNDS:
        return {}

    tasks = []
    for task in state.get("tasks", []):
        if task["status"] in ("failed", "needs_review"):
            feedback = (prompt | llm.get_llm()).invoke({"task": task["description"], "result": task["result"]})
            tasks.append({
                **task,
                "id": task["id"] + "-r",
                "description": feedback.content.strip().removeprefix("Revised Task:").strip(),
                "status": "pending",
                "result": None,
            })
        else:
            tasks.append(task)

    return {"tasks": tasks}


def should_retry(state):
    """Loop back to the executor while rewritten tasks are waiting and retries remain."""
    waiting = any(task["status"] == "pending" for task in state.get("tasks", []))
    return "executor" if waiting and state.get("round", 0) < MAX_ROUNDS else "end"
