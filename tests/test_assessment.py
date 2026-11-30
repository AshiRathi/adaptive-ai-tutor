import pytest
from tutor.assessment import grade_outputs


def test_first_repeat():
    assert grade_outputs("first-repeat", [1, 4, None, None])["correct"]


def test_boolean_not_integer():
    assert grade_outputs("balanced", [1, False, False, True])["passed"] == 3


def test_missing_outputs():
    with pytest.raises(ValueError):
        grade_outputs("balanced", [True])
