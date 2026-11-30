from tutor.simulation import compare, simulate


def test_reproducible():
    assert compare(learners=20, steps=5, draws=100) == compare(learners=20, steps=5, draws=100)


def test_policy_comparison():
    result = compare(learners=20, steps=5, draws=100)
    assert result["evidence"] == "synthetic_only"
    assert -1 <= result["paired_gain"] <= 1
    assert abs(result["paired_gain"] - (result["adaptive_delayed"] - result["fixed_delayed"])) < 1e-9
