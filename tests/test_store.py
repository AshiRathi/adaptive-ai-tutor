import pytest
from tutor.store import SessionStore
from tutor.session import Attempt


def test_persistence_and_isolation(tmp_path):
    path = tmp_path / "sessions.db"
    store = SessionStore(path)
    first, second = store.create(), store.create()
    store.append(first, Attempt("sets", True, False))
    restored = SessionStore(path)
    assert restored.load(first).history == (Attempt("sets", True, False),)
    assert restored.load(second).history == ()
    assert restored.load(first).state("sets").mastery > .2


def test_unknown_session(tmp_path):
    store = SessionStore(tmp_path / "sessions.db")
    with pytest.raises(KeyError):
        store.append("missing", Attempt("sets", True, False))
