"""Small Bayesian learner model with distinct assisted observation likelihoods."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class MasteryModel:
    prior: float = .2
    learn: float = .1
    slip: float = .1
    guess: float = .2
    assisted_guess: float = .6

    def __post_init__(self):
        values = (self.prior, self.learn, self.slip, self.guess, self.assisted_guess)
        if any(not math.isfinite(v) or not 0 < v < 1 for v in values):
            raise ValueError("Parameters must be interior probabilities")
        if not self.guess <= self.assisted_guess < 1-self.slip:
            raise ValueError("Invalid observation likelihoods")

    def update(self, mastery: float, correct: bool, assisted: bool) -> float:
        if not 0 <= mastery <= 1:
            raise ValueError("Invalid mastery")
        known = 1-self.slip
        unknown = self.assisted_guess if assisted else self.guess
        if not correct:
            known, unknown = 1-known, 1-unknown
        posterior = mastery*known/(mastery*known+(1-mastery)*unknown)
        return posterior+(1-posterior)*self.learn
