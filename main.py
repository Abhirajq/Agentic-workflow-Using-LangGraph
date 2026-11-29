from dotenv import load_dotenv

from langgraph_workflow import run_workflow

load_dotenv()

if __name__ == "__main__":
    query = input("Enter your query: ")
    result = run_workflow(query)

    print("\nTasks:")
    for task in result.get("tasks", []):
        print(f"  {task['step']}. [{task['status']}] {task['description']}")
        print(f"     -> {task['result']}")
