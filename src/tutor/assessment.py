"""Output-based assessment without executing submitted source code."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    inputs: tuple
    expected: object


CASES = {
    "first-repeat": (
        Case((1, 2, 1, 2), 1),
        Case((3, 4, 4, 3), 4),
        Case((1, 2, 3), None),
        Case((), None),
    ),
    "balanced": (
        Case(("(()())",), True),
        Case((")(",), False),
        Case(("(()",), False),
        Case(("",), True),
    ),
}


def grade_outputs(exercise, outputs):
    """Compare supplied JSON-compatible outputs; this is not code execution."""
    if exercise not in CASES:
        raise KeyError(exercise)
    cases = CASES[exercise]
    if len(outputs) != len(cases):
        raise ValueError("Supply one output per case")
    passed = [type(value) is type(case.expected) and value == case.expected
              for value, case in zip(outputs, cases)]
    return {"passed": sum(passed), "total": len(cases),
            "correct": all(passed), "case_passed": passed,
            "assessment": "output_prediction"}
