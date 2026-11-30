from tutor.exercises import EXERCISES
from tutor.generation import tutor_message
from tutor.policy import Intervention


class Stub:
    def __init__(self, answer):
        self.answer = answer

    def generate(self, instruction):
        assert "Do not provide executable code" in instruction
        return self.answer


def test_curated_fallback():
    exercise = EXERCISES["first-repeat"]
    assert tutor_message(exercise, Intervention.HINT) == exercise.scaffolds[Intervention.HINT]


def test_code_fence_rejected():
    exercise = EXERCISES["balanced"]
    assert tutor_message(exercise, Intervention.HINT, Stub("```python\npass\n```")) == exercise.scaffolds[Intervention.HINT]


def test_short_conceptual_response():
    assert tutor_message(EXERCISES["balanced"], Intervention.SOCRATIC,
                         Stub("What remains unmatched?")) == "What remains unmatched?"
