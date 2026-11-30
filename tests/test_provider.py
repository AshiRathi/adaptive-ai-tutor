import pytest
httpx = pytest.importorskip("httpx")
from tutor.provider import ChatProvider, configured_provider


def test_provider_response(monkeypatch):
    def post(url, **kwargs):
        assert kwargs["headers"]["Authorization"] == "Bearer test-key"
        assert kwargs["json"]["model"] == "test-model"
        return httpx.Response(200, request=httpx.Request("POST", url),
            json={"choices": [{"message": {"content": "Consider the invariant."}}]})
    monkeypatch.setattr(httpx, "post", post)
    assert ChatProvider("test-key", "test-model").generate("Give a hint") == "Consider the invariant."


def test_provider_failure(monkeypatch):
    def post(*args, **kwargs):
        raise httpx.ReadTimeout("timeout")
    monkeypatch.setattr(httpx, "post", post)
    with pytest.raises(ConnectionError):
        ChatProvider("test-key", "test-model").generate("Give a hint")


def test_unconfigured(monkeypatch):
    monkeypatch.delenv("TUTOR_API_KEY", raising=False)
    assert configured_provider() is None
