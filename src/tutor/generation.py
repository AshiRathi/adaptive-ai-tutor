"""Provider boundary and conservative fallback for tutoring text."""
from typing import Protocol
import re
from .exercises import Exercise
from .policy import Intervention


class Generator(Protocol):
    def generate(self, instruction: str) -> str: ...


def looks_like_solution(text: str) -> bool:
    return bool(re.search(r"```|(?m:^\s*(?:def |class |return |import |from |for .+ in .+:|while .+:))", text))


def tutor_message(exercise: Exercise, intervention: Intervention,
                  generator: Generator | None = None) -> str:
    fallback = exercise.scaffolds[intervention]
    if generator is None:
        return fallback
    instruction = (
        "Provide one short programming tutoring intervention. "
        "Do not provide executable code, pseudocode, or a complete algorithm. "
        f"Intervention: {intervention.value}. Exercise: {exercise.prompt}. "
        f"Conceptual direction: {fallback}"
    )
    try:
        result = generator.generate(instruction).strip()
    except (TimeoutError, ConnectionError):
        return fallback
    if not result or len(result) > 600 or looks_like_solution(result):
        return fallback
    return result
