import io
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from email.message import Message
from urllib.error import HTTPError

import pytest

from agent import web_search


def stub_response(monkeypatch, body, content_type="application/json"):
    def open_request(request, *, timeout):
        assert timeout <= 10
        assert request.full_url == "https://mcp.exa.ai/mcp"
        args = json.loads(request.data)["params"]
        assert args["name"] == "web_search_exa"
        assert args["arguments"]["query"] == "模型发布公告"
        response = io.BytesIO(body)
        response.headers = Message()
        response.headers["Content-Type"] = content_type
        return response

    monkeypatch.setattr(web_search, "_open", open_request)


def reply(text):
    return {"jsonrpc": "2.0", "id": 1, "result": {"content": [{"type": "text", "text": text}]}}


@pytest.mark.parametrize("stream", [True, False])
def test_sources_from_exa_records(monkeypatch, stream):
    def entry(title, url):
        return f"Title: {title}\nURL: {url}\nPublished: 2026-10-01T00:00:00.000Z\nAuthor: A\nHighlights:\n" + "新" * 2000

    entries = [entry("官方公告", "https://example.org/news"), entry("重复", "https://example.org/news"),
               entry("无效链接", "javascript:alert(0)"), entry("登录地址", "https://example.org@elsewhere.invalid/")]
    entries.extend(entry(f"公告 {i}", f"https://example.org/{i}") for i in range(8))
    body = json.dumps(reply("\n\n---\n\n".join(entries)))
    if stream:
        body = 'event: message\r\ndata: {"method":"notifications/progress"}\r\n\r\nevent: message\r\ndata: ' + body
    stub_response(monkeypatch, body.encode(), "text/event-stream" if stream else "application/json")
    sources = web_search.search_web(" 模型发布公告 ")
    assert sources[0] == {"title": "官方公告", "url": "https://example.org/news", "snippet": "新" * 800,
                          "date": "2026-10-01"}
    assert [source["url"] for source in sources[1:]] == [f"https://example.org/{i}" for i in range(4)]


def test_no_matches_and_missing_date(monkeypatch):
    stub_response(monkeypatch, json.dumps(reply("No results found.")).encode())
    assert web_search.search_web("模型发布公告") == []
    stub_response(monkeypatch, json.dumps(reply(
        "Title: Example\nURL: https://example.org\nPublished: N/A\nAuthor: N/A\nHighlights:\n结果"
    )).encode())
    assert "date" not in web_search.search_web("模型发布公告")[0]


@pytest.mark.parametrize("body", [b"{", b"[]", b'{"id":1,"error":{"message":"private data"}}',
                                  json.dumps(reply("upstream unexpected private data")).encode(),
                                  pytest.param(b"x" * 262145, id="oversize")])
def test_unusable_reply_has_sanitized_error(monkeypatch, body):
    stub_response(monkeypatch, body)
    with pytest.raises(web_search.WebSearchError) as error:
        web_search.search_web("模型发布公告")
    assert "private data" not in str(error.value)


@pytest.mark.parametrize("query", ["", "   ", "长" * 301, None])
def test_invalid_query_never_sent(monkeypatch, query):
    monkeypatch.setattr(web_search, "_open", lambda *args, **kwargs: pytest.fail("sent invalid query"))
    with pytest.raises(web_search.WebSearchError, match="搜索词"):
        web_search.search_web(query)


def test_rate_limit(monkeypatch):
    def limited(*args, **kwargs):
        raise HTTPError("https://mcp.exa.ai/mcp", 429, "rate limit", {}, None)

    monkeypatch.setattr(web_search, "_open", limited)
    with pytest.raises(web_search.WebSearchError, match="频率限制"):
        web_search.search_web("模型发布公告")


def test_cancel_during_network_wait_does_not_leak_into_next_request(monkeypatch):
    entered = threading.Event()
    release = threading.Event()
    cancel = threading.Event()

    def delayed(query, cancel_event, deadline):
        if query == "第一轮":
            entered.set()
            release.wait(3)
        return [{"title": query}]

    monkeypatch.setattr(web_search, "_fetch", delayed)
    with ThreadPoolExecutor(max_workers=1) as callers:
        first = callers.submit(web_search.search_web, "第一轮", cancel_event=cancel)
        try:
            assert entered.wait(1)
            cancel.set()
            with pytest.raises(InterruptedError):
                first.result(timeout=0.5)
            assert web_search.search_web("第二轮") == [{"title": "第二轮"}]
        finally:
            release.set()


def test_deadline_and_slots_bound_stalled_connections(monkeypatch):
    release = threading.Event()
    slots = threading.BoundedSemaphore(1)
    monkeypatch.setattr(web_search, "_TOTAL_TIMEOUT", 0.1)
    monkeypatch.setattr(web_search, "_CONNECTION_SLOTS", slots)
    monkeypatch.setattr(web_search, "_fetch", lambda *args: release.wait(3))
    try:
        with pytest.raises(web_search.WebSearchError, match="超时"):
            web_search.search_web("第一轮")
        with pytest.raises(web_search.WebSearchError, match="请求较多"):
            web_search.search_web("第二轮")
    finally:
        release.set()
    assert slots.acquire(timeout=1)
    slots.release()


def test_cancelled_before_dispatch(monkeypatch):
    monkeypatch.setattr(web_search, "_fetch", lambda *args: pytest.fail("sent canceled query"))
    cancel = threading.Event()
    cancel.set()
    with pytest.raises(InterruptedError):
        web_search.search_web("模型发布公告", cancel_event=cancel)
