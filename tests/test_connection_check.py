import httpx
import pytest

from agent.agent_config import AgentConfigStore
from agent.connection_check import check_connection
from config import Settings


@pytest.fixture
def store(tmp_path):
    store = AgentConfigStore(tmp_path / "config.json", settings_loader=lambda: Settings(api_key=""))
    store.update({"api_key": "saved-secret", "base_url": "https://api.example/v1", "model": "test-model"})
    return store


@pytest.fixture
def requests(monkeypatch):
    calls = []

    def post(url, **kwargs):
        calls.append((url, kwargs))
        return httpx.Response(200, json={"choices": [{"message": {"content": "private-response"}}]})

    monkeypatch.setattr(httpx, "post", post)
    return calls


@pytest.mark.parametrize(("payload", "url", "key"), [
    ({"api_key": "", "base_url": "https://api.example/v1/"}, "https://api.example/v1", "saved-secret"),
    ({"api_key": " temporary-secret ", "base_url": "http://localhost:8080/v1"}, "http://localhost:8080/v1", "temporary-secret"),
])
def test_connection_uses_current_model_and_never_saves(store, requests, payload, url, key):
    before = store.path.read_bytes()
    result = check_connection(store, payload)

    assert result["ok"] and result["model"] == "test-model" and result["elapsed_ms"] >= 0
    assert key not in str(result) and "private-response" not in str(result)
    assert store.path.read_bytes() == before
    (target, request), = requests
    assert target == url + "/chat/completions"
    assert request["headers"]["Authorization"] == f"Bearer {key}"
    assert request["json"]["model"] == "test-model" and request["json"]["max_tokens"] <= 32
    assert len(request["json"]["messages"]) == 1
    assert not request["follow_redirects"] and 0 < request["timeout"] <= 15


@pytest.mark.parametrize("payload", [
    {"base_url": "https://elsewhere.example/v1"},
    {"base_url": "https://api.example/different/path", "api_key": " "},
    {"clear_api_key": True},
    {"api_key": 1},
    {"api_key": "new-secret", "base_url": "file:///etc"},
    {"api_key": "new-secret", "base_url": "https://name:new-secret@foo.example"},
    {"api_key": "new-secret", "base_url": "https://foo.example:bad"},
])
def test_unsafe_or_invalid_settings_never_send_a_key(store, requests, payload):
    result = check_connection(store, payload)
    assert not result["ok"] and "secret" not in str(result)
    assert not requests


def test_unconfigured_key_does_not_create_config(tmp_path, requests):
    store = AgentConfigStore(tmp_path / "config.json", settings_loader=lambda: Settings(api_key=""))
    result = check_connection(store, {})
    assert not result["ok"] and "API Key" in result["message"]
    assert not requests and not store.path.exists()


@pytest.mark.parametrize(("failure", "hint"), [
    (200, "响应"),
    (302, "重定向"),
    (401, "API Key"),
    (402, "余额"),
    (404, "模型"),
    (429, "频繁"),
    (503, "服务"),
    (httpx.ReadTimeout("private-detail"), "超时"),
    (httpx.ConnectError("private-detail"), "网络"),
])
def test_connection_failures_do_not_leak_provider_details_or_retry(store, monkeypatch, failure, hint):
    calls = []

    def post(*args, **kwargs):
        calls.append(True)
        if isinstance(failure, Exception):
            raise failure
        return httpx.Response(failure, text="private-detail")

    monkeypatch.setattr(httpx, "post", post)
    result = check_connection(store, {})
    assert not result["ok"] and hint in result["message"]
    assert "private-detail" not in str(result) and "saved-secret" not in str(result)
    assert len(calls) == 1
