"""SQLite persistence for pseudonymous tutoring sessions."""
import sqlite3
from contextlib import closing
from uuid import uuid4
from .session import Session, Attempt


class SessionStore:
    def __init__(self, path):
        self.path = str(path)
        with closing(self.connect()) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY);
                CREATE TABLE IF NOT EXISTS attempts (
                    id INTEGER PRIMARY KEY,
                    session_id TEXT NOT NULL REFERENCES sessions(id),
                    skill TEXT NOT NULL,
                    correct INTEGER NOT NULL CHECK(correct IN (0,1)),
                    assisted INTEGER NOT NULL CHECK(assisted IN (0,1))
                );
                CREATE INDEX IF NOT EXISTS attempts_session ON attempts(session_id, id);
            """)

    def connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def create(self):
        key = uuid4().hex
        with closing(self.connect()) as db, db:
            db.execute("INSERT INTO sessions VALUES (?)", (key,))
        return key

    def load(self, key):
        with closing(self.connect()) as db:
            if not db.execute("SELECT 1 FROM sessions WHERE id=?", (key,)).fetchone():
                raise KeyError(key)
            rows = db.execute(
                "SELECT skill, correct, assisted FROM attempts WHERE session_id=? ORDER BY id",
                (key,)).fetchall()
        session = Session()
        for skill, correct, assisted in rows:
            session.record(Attempt(skill, bool(correct), bool(assisted)))
        return session

    def append(self, key, attempt):
        if not attempt.skill.strip():
            raise ValueError("Skill cannot be empty")
        with closing(self.connect()) as db, db:
            if not db.execute("SELECT 1 FROM sessions WHERE id=?", (key,)).fetchone():
                raise KeyError(key)
            db.execute("INSERT INTO attempts(session_id,skill,correct,assisted) VALUES (?,?,?,?)",
                       (key, attempt.skill, int(attempt.correct), int(attempt.assisted)))
