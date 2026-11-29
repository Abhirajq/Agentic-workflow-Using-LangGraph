# Agentic Workflow using LangGraph

A small plan → execute → reflect agent built with [LangGraph](https://github.com/langchain-ai/langgraph) and LangChain. A planner model splits a request into sub-tasks, an executor runs each one through simple tools, and a reflection model rewrites tasks that failed or that no tool could handle. Rewritten tasks are retried once.

**Stack:** Python · LangGraph · LangChain · OpenAI API · pytest

## How it works

```
planner ──▶ executor ──▶ reflector ──▶ done
               ▲             │
               └── retry ────┘   (rewritten tasks, once)
```

1. **Planner** (`agents/plan_agent.py`) asks the model to break the query into one sub-task per line, and strips list markers such as `1.` or `-`.
2. **Executor** (`agents/tool_agent.py`) runs pending tasks through the tools in `utils/helpers.py`:
   - **Calculator:** finds an arithmetic expression in the task and evaluates it with a safe parser. Only numbers and `+ - * / // % **` are allowed; `eval()` is never used.
   - **Explain:** a placeholder that returns a template sentence.
   - Anything else gets a placeholder result. Placeholder results are marked `needs_review`, and errors are marked `failed`.
3. **Reflector** (`agents/reflection_agent.py`) asks the model to rewrite each `failed` or `needs_review` task as a clearer sub-task. While a retry remains, the graph loops back to the executor.

The toolset is deliberately minimal: the calculator is the only real tool, so the project is mainly a demonstration of the graph's control flow.

## Run it

```bash
git clone https://github.com/Abhirajq/Agentic-workflow-Using-LangGraph.git
cd Agentic-workflow-Using-LangGraph
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then add your OPENAI_API_KEY
python main.py
```

The model defaults to `gpt-4o-mini`. Set `OPENAI_MODEL` in `.env` to change it.

## Tests

The tests replace the model with scripted replies, so they need no API key:

```bash
pip install pytest
pytest
```

They cover the safe calculator, including attempts to run code, plus tool routing and the full graph: a rewritten task is retried and solved, and retries stop after the last round.

## Project structure

```
agents/
├── llm.py                Chat model, created on first use
├── plan_agent.py         Task decomposition
├── tool_agent.py         Runs pending tasks through the tools
└── reflection_agent.py   Rewrites failed or placeholder tasks; retry decision
utils/
└── helpers.py            Tools: safe calculator, placeholder explainer
langgraph_workflow.py     Graph definition
main.py                   Command-line entry point
tests/                    pytest suite
```
