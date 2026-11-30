"""Intervention selection independent of the text generation backend."""
from dataclasses import dataclass
from enum import Enum
import math


class Intervention(str, Enum):
    RETRIEVAL = "retrieval_question"
    SOCRATIC = "socratic_question"
    HINT = "conceptual_hint"
    EXPLANATION = "conceptual_explanation"


@dataclass(frozen=True)
class LearnerState:
    mastery: float
    failed_attempts: int = 0
    hints_used: int = 0

    def __post_init__(self):
        if not math.isfinite(self.mastery) or not 0 <= self.mastery <= 1:
            raise ValueError("Mastery must be a probability")
        if self.failed_attempts < 0 or self.hints_used < 0:
            raise ValueError("Counts cannot be negative")


def choose_intervention(state: LearnerState) -> Intervention:
    if state.failed_attempts >= 3:
        return Intervention.EXPLANATION
    if state.mastery >= .8 and state.failed_attempts == 0:
        return Intervention.RETRIEVAL
    if state.mastery < .4 or state.failed_attempts >= 2:
        return Intervention.HINT
    return Intervention.SOCRATIC
