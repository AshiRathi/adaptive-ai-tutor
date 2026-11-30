"""Optional OpenAI-compatible text generation adapter."""
import os
import httpx


class ChatProvider:
    def __init__(self, api_key, model, endpoint="https://api.openai.com/v1/chat/completions"):
        self.api_key = api_key
        self.model = model
        self.endpoint = endpoint

    def generate(self, instruction):
        try:
            response = httpx.post(self.endpoint,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={"model": self.model, "messages": [
                    {"role": "system", "content": "You are a programming tutor. Give conceptual guidance, never complete solutions."},
                    {"role": "user", "content": instruction}]},
                timeout=15, follow_redirects=False)
            response.raise_for_status()
            result = response.json()["choices"][0]["message"]["content"]
            if not isinstance(result, str):
                raise ValueError("Expected text response")
            return result
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
            raise ConnectionError("Generation provider unavailable") from None


def configured_provider():
    key = os.environ.get("TUTOR_API_KEY")
    model = os.environ.get("TUTOR_MODEL")
    if not key or not model:
        return None
    return ChatProvider(key, model)
