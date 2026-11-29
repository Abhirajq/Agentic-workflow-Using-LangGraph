import ast
import operator
import re

NO_TOOL = "This sub-task was executed. No specific tool matched, so a placeholder result is returned."
EXPLAIN_SUFFIX = "This is a placeholder explanation."

_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

# Runs of digits, operators, parentheses and spaces: candidate arithmetic expressions.
_EXPRESSION = re.compile(r"[\d.\s()+\-*/%^]*\d[\d.\s()+\-*/%^]*")
# A number followed by an operator and another number or "(": it really is a calculation.
_HAS_OPERATOR = re.compile(r"\d\s*(?:\*\*|//|[+\-*/%^])\s*[\d(]")


def safe_eval(expression: str) -> float:
    """Evaluate plain arithmetic without eval(): numbers, + - * / // % ** and parentheses only."""

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
            left, right = evaluate(node.left), evaluate(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("exponent too large")
            return _OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPERATORS:
            return _OPERATORS[type(node.op)](evaluate(node.operand))
        raise ValueError("only numbers and arithmetic operators are allowed")

    return evaluate(ast.parse(expression.replace("^", "**"), mode="eval"))


def find_expression(task: str):
    """The longest arithmetic expression in the text, or None if the text has no calculation."""
    candidates = [m.group().strip().rstrip(".").strip() for m in _EXPRESSION.finditer(task)]
    candidates = [c for c in candidates if _HAS_OPERATOR.search(c)]
    return max(candidates, key=len) if candidates else None


def is_placeholder(result: str) -> bool:
    """True when no real tool produced the result, so the task needs review."""
    return result == NO_TOOL or result.endswith(EXPLAIN_SUFFIX)


def run_tool(task: str) -> str:
    """Route a sub-task to a tool. Raises ValueError when a calculation can't be evaluated."""
    expression = find_expression(task)
    if expression is not None:
        try:
            return f"Math Result: {safe_eval(expression):g}"
        except (SyntaxError, ValueError, ZeroDivisionError, OverflowError) as error:
            raise ValueError(f"could not evaluate {expression!r}: {error}") from error

    if "explain" in task.lower():
        keyword = re.sub(r"(?i)\bexplain\b", "", task).strip(" :.")
        return f"{keyword.title()} is a concept that you'd usually describe in detail. {EXPLAIN_SUFFIX}"

    return NO_TOOL
