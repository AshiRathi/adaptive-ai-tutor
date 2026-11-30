import pytest
from tutor.mastery import MasteryModel
from tutor.session import Session, Attempt
from tutor.policy import Intervention


def test_assisted_success_is_weaker_evidence():
    model = MasteryModel()
    assert model.update(.3, True, True) < model.update(.3, True, False)


def test_skill_states_are_independent():
    session = Session()
    session.record(Attempt("loops", True, False))
    assert session.state("loops").mastery > session.state("arrays").mastery
    assert len(session.history) == 1


def test_repeated_failure_escalates_and_success_resets():
    session = Session()
    for _ in range(3):
        session.record(Attempt("loops", False, True))
    assert session.intervention("loops") == Intervention.EXPLANATION
    assert session.state("loops").hints_used == 3
    assert session.record(Attempt("loops", True, False)).failed_attempts == 0


def test_empty_skill_rejected():
    with pytest.raises(ValueError):
        Session().record(Attempt("", True, False))
