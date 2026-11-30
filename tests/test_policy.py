import pytest
from tutor.policy import LearnerState, Intervention, choose_intervention


@pytest.mark.parametrize("state, expected", [
    (LearnerState(.9), Intervention.RETRIEVAL),
    (LearnerState(.6), Intervention.SOCRATIC),
    (LearnerState(.2), Intervention.HINT),
    (LearnerState(.9, 3), Intervention.EXPLANATION),
])
def test_policy(state, expected):
    assert choose_intervention(state) == expected


def test_invalid_mastery():
    with pytest.raises(ValueError):
        LearnerState(float("nan"))
