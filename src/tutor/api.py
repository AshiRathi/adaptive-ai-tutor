"""Local research API. Attempt outcomes are self-reported, not graded."""
from dataclasses import asdict
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, StrictBool
from .store import SessionStore
from .session import Attempt
from .exercises import EXERCISES
from .generation import tutor_message
from .assessment import CASES, grade_outputs
from typing import Any
from pydantic import Field


class AttemptInput(BaseModel):
    exercise: str
    correct: StrictBool
    assisted: StrictBool


class OutputInput(BaseModel):
    outputs: list[Any] = Field(max_length=32)
    assisted: StrictBool


def create_app(store: SessionStore, generator=None):
    app = FastAPI(title="Adaptive Tutor Research API")

    def session(key):
        try:
            return store.load(key)
        except KeyError:
            raise HTTPException(404, "Session not found") from None

    def exercise(key):
        if key not in EXERCISES:
            raise HTTPException(404, "Exercise not found")
        return EXERCISES[key]

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/exercises")
    def exercises():
        return [{"key": e.key, "skill": e.skill, "prompt": e.prompt}
                for e in EXERCISES.values()]

    @app.post("/sessions", status_code=201)
    def create_session():
        return {"session_id": store.create()}

    @app.post("/sessions/{key}/attempts")
    def record(key: str, body: AttemptInput):
        e = exercise(body.exercise)
        session(key)
        store.append(key, Attempt(e.skill, body.correct, body.assisted))
        return {"state": asdict(session(key).state(e.skill)),
                "assessment": "self_reported"}

    @app.get("/sessions/{key}/guidance/{exercise_key}")
    def guidance(key: str, exercise_key: str):
        e = exercise(exercise_key)
        learner = session(key)
        intervention = learner.intervention(e.skill)
        return {"intervention": intervention.value,
                "message": tutor_message(e, intervention, generator),
                "state": asdict(learner.state(e.skill))}

    @app.get("/exercises/{exercise_key}/cases")
    def cases(exercise_key: str):
        exercise(exercise_key)
        return {"inputs": [case.inputs for case in CASES[exercise_key]]}

    @app.post("/sessions/{key}/assessment/{exercise_key}")
    def assess(key: str, exercise_key: str, body: OutputInput):
        e = exercise(exercise_key)
        session(key)
        try:
            result = grade_outputs(exercise_key, body.outputs)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None
        store.append(key, Attempt(e.skill, result["correct"], body.assisted))
        return {**result, "state": asdict(session(key).state(e.skill))}

    return app
