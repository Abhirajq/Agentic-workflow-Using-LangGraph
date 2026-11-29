from utils.helpers import is_placeholder, run_tool


def tool_agent(state):
    """Run every pending task through the tools. Finished tasks are left as they are."""
    tasks = []
    for task in state.get("tasks", []):
        if task["status"] != "pending":
            tasks.append(task)
            continue

        task = dict(task)
        try:
            result = run_tool(task["description"])
            task["result"] = result
            task["status"] = "needs_review" if is_placeholder(result) else "complete"
        except Exception as error:
            task["status"] = "failed"
            task["result"] = f"Error: {error}"
        tasks.append(task)

    return {"tasks": tasks, "round": state.get("round", 0) + 1}
