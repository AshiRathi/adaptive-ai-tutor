"""In-memory skill-specific tutoring sessions; no external model calls."""
from dataclasses import dataclass, field
from .mastery import MasteryModel
from .policy import LearnerState, Intervention, choose_intervention


@dataclass(frozen=True)
class Attempt:
    skill: str
    correct: bool
    assisted: bool


@dataclass
class Session:
    model: MasteryModel = field(default_factory=MasteryModel)
    _states: dict[str, LearnerState] = field(default_factory=dict, init=False)
    _history: list[Attempt] = field(default_factory=list, init=False)

    def state(self, skill: str) -> LearnerState:
        if not skill.strip():
            raise ValueError("Skill cannot be empty")
        return self._states.get(skill, LearnerState(self.model.prior))

    def record(self, attempt: Attempt) -> LearnerState:
        previous = self.state(attempt.skill)
        updated = LearnerState(
            self.model.update(previous.mastery, attempt.correct, attempt.assisted),
            0 if attempt.correct else previous.failed_attempts+1,
            previous.hints_used+int(attempt.assisted),
        )
        self._states[attempt.skill] = updated
        self._history.append(attempt)
        return updated

    def intervention(self, skill: str) -> Intervention:
        return choose_intervention(self.state(skill))

    @property
    def history(self) -> tuple[Attempt, ...]:
        return tuple(self._history)
