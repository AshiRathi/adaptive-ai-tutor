"""Curated exercises with intervention-specific scaffolding."""
from dataclasses import dataclass
from .policy import Intervention


@dataclass(frozen=True)
class Exercise:
    key: str
    skill: str
    prompt: str
    scaffolds: dict[Intervention, str]


EXERCISES = {
    "first-repeat": Exercise("first-repeat", "sets",
        "Return the first value encountered twice in a sequence, or None.",
        {
            Intervention.RETRIEVAL: "What operation checks membership in a set?",
            Intervention.SOCRATIC: "What information must survive between iterations?",
            Intervention.HINT: "Track values encountered before the current position.",
            Intervention.EXPLANATION: "A set represents previously encountered values. Membership can distinguish a new value from a repeated one.",
        }),
    "balanced": Exercise("balanced", "stacks",
        "Determine whether a string of parentheses is balanced.",
        {
            Intervention.RETRIEVAL: "Which data structure removes the most recently added item first?",
            Intervention.SOCRATIC: "What does an unmatched closing parenthesis tell you?",
            Intervention.HINT: "Track opening parentheses that have not yet been matched.",
            Intervention.EXPLANATION: "A stack stores unmatched opening symbols. A closing symbol requires a corresponding opening symbol, and no unmatched symbols should remain.",
        }),
}
