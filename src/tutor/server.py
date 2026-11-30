"""Local ASGI entry point."""
import os
from .api import create_app
from .store import SessionStore

from .provider import configured_provider

app = create_app(SessionStore(os.environ.get("TUTOR_DB", "tutor.db")), configured_provider())
