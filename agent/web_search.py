"""Search Exa's public, keyless MCP service using only a user-supplied query."""

import json
import re
import threading
import time
from concurrent.futures import Future, wait
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


MAX_QUERY_LENGTH = 300
MAX_RESULTS = 5
_MAX_BYTES = 256 * 1024
_TOTAL_TIMEOUT = 12
_CONNECTION_SLOTS = threading.BoundedSemaphore(4)
_ENDPOINT = "https://mcp.exa.ai/mcp"
_BAD_RESPONSE = "搜索服务返回了无法识别的数据，请稍后重试。"


class WebSearchError(RuntimeError):
    """A presentable search failure without the query or upstream body."""


class _NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_open = build_opener(_NoRedirects()).open


def _source_url(value: str) -> bool:
    if len(value) > 2048 or re.search(r"[\s\x00-\x1f\x7f\\]", value):
        return False
    try:
        url = urlsplit(value)
        return url.scheme in {"http", "https"} and bool(url.hostname) and url.username is None
    except ValueError:
        return False


def _sources(reply: dict) -> list[dict[str, str]]:
    result = reply.get("result")
    if "error" in reply or not isinstance(result, dict) or result.get("isError"):
        raise WebSearchError("Exa 未能完成这次搜索，请稍后重试。")
    blocks = result.get("content")
    if not isinstance(blocks, list):
        raise WebSearchError(_BAD_RESPONSE)
    sources = []
    seen = set()
    for block in blocks:
        if not isinstance(block, dict) or block.get("type") != "text" or not isinstance(block.get("text"), str):
            continue
        text = block["text"].replace("\r\n", "\n").strip()
        if not text or text.lower().startswith("no results"):
            continue
        if not text.startswith("Title:"):
            raise WebSearchError(_BAD_RESPONSE)
        for entry in re.split(r"\n---\n+(?=Title:)", text):
            header, _, excerpt = entry.partition("\nHighlights:")
            fields = dict(line.split(": ", 1) for line in header.splitlines() if ": " in line)
            title = fields.get("Title", "").strip()
            url = fields.get("URL", "").strip()
            if not title or url in seen or not _source_url(url):
                continue
            source = {"title": title[:240], "url": url, "snippet": " ".join(excerpt.split())[:800]}
            published = fields.get("Published", "")
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:T[\d:.+-]+Z?)?", published):
                source["date"] = published[:10]
            sources.append(source)
            seen.add(url)
            if len(sources) == MAX_RESULTS:
                return sources
    return sources


def _decode_reply(raw: bytes, content_type: str) -> dict:
    text = raw.decode("utf-8")
    if content_type == "text/event-stream":
        # Exa sends one JSON-RPC message as an SSE data field. Ignore progress events.
        for event in text.replace("\r\n", "\n").split("\n\n"):
            data = "\n".join(line[5:].lstrip(" ") for line in event.splitlines() if line.startswith("data:"))
            if data:
                reply = json.loads(data)
                if isinstance(reply, dict) and reply.get("id") == 1:
                    return reply
    elif content_type == "application/json":
        reply = json.loads(text)
        if isinstance(reply, dict) and reply.get("id") == 1:
            return reply
    raise WebSearchError(_BAD_RESPONSE)


def _check_active(cancel_event, deadline):
    if cancel_event is not None and cancel_event.is_set():
        raise InterruptedError("联网搜索已停止。")
    if time.monotonic() >= deadline:
        raise WebSearchError("搜索请求超时，请稍后重试。")


def _fetch(query, cancel_event, deadline):
    arguments = {
        "query": query.strip(),
        "numResults": MAX_RESULTS,
        "objective": "Prioritize current first-party sources that directly answer the query.",
    }
    payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": "web_search_exa", "arguments": arguments}}
    request = Request(_ENDPOINT, data=json.dumps(payload).encode("utf-8"), headers={
        "Content-Type": "application/json", "Accept": "application/json, text/event-stream",
        "User-Agent": "MoreThanDone/0.2",
    })
    try:
        _check_active(cancel_event, deadline)
        with _open(request, timeout=8) as response:
            raw = bytearray()
            while True:
                _check_active(cancel_event, deadline)
                chunk = response.read1(16384)
                if not chunk:
                    break
                raw.extend(chunk)
                if len(raw) > _MAX_BYTES:
                    raise WebSearchError("搜索服务响应过大，请缩小搜索范围后重试。")
            return _sources(_decode_reply(raw, response.headers.get_content_type()))
    except InterruptedError:
        raise
    except HTTPError as exc:
        if exc.code == 429:
            raise WebSearchError("Exa 的免费搜索请求已达到频率限制，请稍后重试。") from exc
        raise WebSearchError(f"搜索服务暂不可用（HTTP {exc.code}）。") from exc
    except (HTTPException, OSError) as exc:
        raise WebSearchError("无法连接搜索服务或请求超时，请检查网络后重试。") from exc
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise WebSearchError(_BAD_RESPONSE) from exc


def search_web(query: str, *, cancel_event: threading.Event | None = None) -> list[dict[str, str]]:
    """Return sources for one query and let the caller stop during DNS or socket I/O."""
    if not isinstance(query, str) or not 1 <= len(query.strip()) <= MAX_QUERY_LENGTH:
        raise WebSearchError(f"搜索词须为 1 至 {MAX_QUERY_LENGTH} 个字符。")
    deadline = time.monotonic() + _TOTAL_TIMEOUT
    _check_active(cancel_event, deadline)
    slots = _CONNECTION_SLOTS
    if not slots.acquire(blocking=False):
        raise WebSearchError("正在等待的搜索请求较多，请稍后重试。")
    result = Future()

    def fetch():
        try:
            sources = _fetch(query, cancel_event, deadline)
        except Exception as exc:
            result.set_exception(exc)
        else:
            result.set_result(sources)
        finally:
            slots.release()

    # A canceled DNS lookup may still hold its slot, but cannot publish to another turn.
    try:
        threading.Thread(target=fetch, name="mtd-web-search", daemon=True).start()
    except RuntimeError:
        slots.release()
        raise WebSearchError("暂时无法启动搜索，请稍后重试。") from None
    while not result.done():
        _check_active(cancel_event, deadline)
        wait([result], timeout=0.05)
    _check_active(cancel_event, deadline)
    return result.result()
