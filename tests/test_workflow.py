"""Runs the whole graph with a scripted stand-in for the chat model, so no API key is needed."""
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from agents import llm
from langgraph_workflow import run_workflow


def use_model_replies(monkeypatch, replies):
    model = FakeListChatModel(responses=replies)
    monkeypatch.setattr(llm, "get_llm", lambda: model)
    return model


def test_rewritten_task_is_retried_and_solved(monkeypatch):
    use_model_replies(monkeypatch, [
        "1. Calculate 6 * 7\n2. Explain recursion",  # planner
        "Calculate 2 + 2",                            # reflection rewrites the placeholder task
    ])

    result = run_workflow("Do some maths and explain recursion")
    tasks = result["tasks"]

    assert [t["status"] for t in tasks] == ["complete", "complete"]
    assert tasks[0]["result"] == "Math Result: 42"
    assert tasks[1]["id"].endswith("-r") and tasks[1]["result"] == "Math Result: 4"
    assert result["round"] == 2


def test_retries_stop_after_the_last_round(monkeypatch):
    use_model_replies(monkeypatch, [
        "Summarise the meeting",           # planner: no tool can do this
        "Write a short meeting summary",   # reflection: still no tool
    ])

    result = run_workflow("Summarise the meeting")
    (task,) = result["tasks"]

    assert task["status"] == "needs_review"
    assert task["id"].endswith("-r")
    assert result["round"] == 2


def test_list_markers_are_stripped_from_planned_tasks(monkeypatch):
    use_model_replies(monkeypatch, ["1. Calculate 1 + 1\n- Calculate 2 * 3\n\n* Calculate 10 / 4"])

    tasks = run_workflow("three sums")["tasks"]

    assert [t["description"] for t in tasks] == ["Calculate 1 + 1", "Calculate 2 * 3", "Calculate 10 / 4"]
    assert [t["result"] for t in tasks] == ["Math Result: 2", "Math Result: 6", "Math Result: 2.5"]
