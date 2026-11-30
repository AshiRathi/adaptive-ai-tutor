# Local demo

Run `docker compose up --build` and open http://localhost:8501. The API is bound to loopback on port 8000. Optional TUTOR_API_KEY and TUTOR_MODEL environment variables enable generation; otherwise curated guidance is used. Use synthetic sessions only. The demo lacks authentication and must not be exposed publicly. Run `docker compose down` to stop; add `-v` only to intentionally erase stored sessions.
