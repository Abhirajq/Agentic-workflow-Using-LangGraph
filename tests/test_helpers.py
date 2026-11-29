import pytest

from utils.helpers import NO_TOOL, find_expression, is_placeholder, run_tool, safe_eval


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("2 + 3 * 4", 14),
        ("(2 + 3) * 4", 20),
        ("2^10", 1024),
        ("7 // 2", 3),
        ("-3 + 1.5", -1.5),
    ],
)
def test_safe_eval_does_arithmetic(expression, expected):
    assert safe_eval(expression) == expected


@pytest.mark.parametrize(
    "expression",
    ["__import__('os').system('echo hacked')", "open('secrets.txt')", "x + 1", "2 ** 100000", "[1, 2]"],
)
def test_safe_eval_refuses_anything_but_arithmetic(expression):
    with pytest.raises((ValueError, SyntaxError)):
        safe_eval(expression)


def test_find_expression_picks_the_calculation_out_of_a_sentence():
    assert find_expression("Calculate 12 * (3 + 4) for the report.") == "12 * (3 + 4)"
    assert find_expression("Step 2: explain recursion") is None  # a number alone is not a calculation


def test_run_tool_routes_to_the_calculator():
    assert run_tool("Calculate 12 * (3 + 4)") == "Math Result: 84"


def test_run_tool_reports_bad_calculations_as_errors():
    with pytest.raises(ValueError):
        run_tool("Calculate 1 / 0")


def test_placeholder_results_are_flagged_for_review():
    assert is_placeholder(run_tool("Explain recursion"))
    assert run_tool("Summarise the meeting") == NO_TOOL
    assert is_placeholder(NO_TOOL)
    assert not is_placeholder(run_tool("What is 6 * 7?"))
