"""Local ASGI entry point."""
import os
from .api import create_app
from .store import SessionStore

app = create_app(SessionStore(os.environ.get("TUTOR_DB", "tutor.db")))
