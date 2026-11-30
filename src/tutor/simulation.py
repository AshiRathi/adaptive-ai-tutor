"""Paired synthetic policy comparison; not evidence of human learning."""
import random
import statistics
from .policy import Intervention
from .session import Session, Attempt

LEARNING = {Intervention.RETRIEVAL: .09, Intervention.SOCRATIC: .13,
            Intervention.HINT: .12, Intervention.EXPLANATION: .08}


def simulate(policy, seed=42, learners=200, steps=20):
    if policy not in ("fixed", "adaptive") or learners < 2 or steps < 1:
        raise ValueError("Invalid simulation configuration")
    rng = random.Random(seed)
    outcomes = []
    immediate = []
    for _ in range(learners):
        mastered = rng.random() < .2
        session = Session()
        for _ in range(steps):
            intervention = (Intervention.HINT if policy == "fixed"
                            else session.intervention("sets"))
            assisted = intervention != Intervention.RETRIEVAL
            correct = rng.random() < (.9 if mastered else (.6 if assisted else .2))
            transition = rng.random()
            mastered = mastered or transition < LEARNING[intervention]
            session.record(Attempt("sets", correct, assisted))
            immediate.append(correct)
        outcomes.append(int(rng.random() < (.9 if mastered else .2)))
    return outcomes, statistics.mean(immediate)


def compare(seed=42, learners=200, steps=20, draws=1000):
    if draws < 100:
        raise ValueError("At least 100 bootstrap draws required")
    fixed, fixed_immediate = simulate("fixed", seed, learners, steps)
    adaptive, adaptive_immediate = simulate("adaptive", seed, learners, steps)
    differences = [a-f for a, f in zip(adaptive, fixed)]
    rng = random.Random(seed+1)
    samples = sorted(statistics.mean(rng.choices(differences, k=learners))
                     for _ in range(draws))
    return {"evidence": "synthetic_only", "seed": seed, "learners": learners,
            "steps": steps, "fixed_delayed": statistics.mean(fixed),
            "adaptive_delayed": statistics.mean(adaptive),
            "fixed_immediate": fixed_immediate, "adaptive_immediate": adaptive_immediate,
            "paired_gain": statistics.mean(differences),
            "ci95": [samples[int(.025*draws)], samples[int(.975*draws)]],
            "assumed_learning_rates": {k.value:v for k,v in LEARNING.items()}}


if __name__ == "__main__":
    import json
    print(json.dumps(compare(), indent=2))
