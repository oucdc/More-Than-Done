"""Exercise context compaction and recovery through the SDK against loopback HTTP."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading

import pytest

from agent.agent_config import AgentConfigStore
from agent.conversations import ConversationStore
from agent.local_agent import AgentSession
from agent.workspace import WorkspaceManager
from config import Settings


MARKER = "原文中段的核对编号-0726"
OFFSET = 4000
ORIGINAL = "A" * OFFSET + MARKER + "B" * 11000
NOTE = "首轮提供的长材料中包含需要核对的编号。"
LOOKUP = "请回查原文中段的编号。"


class LoopbackProvider(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if self.path != "/v1/chat/completions":
            self.send_error(404)
            return
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(request)
        messages = request["messages"]
        if request.get("response_format") == {"type": "json_object"}:
            if self.server.fail_summary:
                self.unavailable()
                return
            rows = json.loads(messages[-1]["content"])
            notes = [{"ref": rows[0]["ref"], "text": NOTE}]
            choice = {"index": 0, "finish_reason": "stop", "message": {
                "role": "assistant", "content": json.dumps({"notes": notes}, ensure_ascii=False),
            }}
            reply = {"id": "summary", "object": "chat.completion", "created": 0,
                     "model": request["model"], "choices": [choice]}
            self.respond(200, "application/json", json.dumps(reply).encode())
            return

        last = messages[-1]
        if last["role"] == "user" and last["content"] == "让主请求返回 503":
            self.unavailable()
            return
        if last["role"] == "user" and last["content"] == LOOKUP:
            memory = next(message["content"] for message in messages if message["role"] == "assistant"
                          and NOTE in (message.get("content") or ""))
            source = next(note["ref"] for note in json.loads(memory.split("\n", 1)[1]) if note["text"] == NOTE)
            call = {"index": 0, "id": "source-lookup", "type": "function", "function": {
                "name": "read_chat_history", "arguments": json.dumps({"ref": source, "offset": OFFSET}),
            }}
            delta, finish = {"tool_calls": [call]}, "tool_calls"
        elif last["role"] == "tool":
            delta, finish = {"content": "已回查原文。"}, "stop"
        elif last["content"] == ORIGINAL:
            delta, finish = {"content": "已接收整段材料。" + "a" * 6000}, "stop"
        else:
            delta, finish = {"content": "完成本轮。"}, "stop"
        frame = {"id": "main", "object": "chat.completion.chunk", "created": 0, "model": request["model"],
                 "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
        self.respond(200, "text/event-stream", ("data: " + json.dumps(frame) + "\n\ndata: [DONE]\n\n").encode())

    def unavailable(self):
        self.respond(503, "application/json", b'{"error":{"message":"mock unavailable"}}')

    def respond(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


@pytest.fixture
def workbench(tmp_path, monkeypatch):
    for name in ("NO_PROXY", "no_proxy"):
        monkeypatch.setenv(name, "127.0.0.1")
    server = ThreadingHTTPServer(("127.0.0.1", 0), LoopbackProvider)
    server.requests = []
    server.fail_summary = False
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/v1"
        settings = Settings(api_key="fixture-key", model="fixture-model", base_url=url)
        config = AgentConfigStore(tmp_path / "config.json", settings_loader=lambda: settings)
        config.update({"context_window": 30_000})
        manager = WorkspaceManager(config, ConversationStore(tmp_path / "chats.json"), AgentSession(config))
        workspace = tmp_path / "project"
        workspace.mkdir()
        chat = manager.create_project({"workspace": str(workspace)})["active_conversation_id"]
        manager.set_mode("do", conversation_id=chat, mode_revision=0)
        yield manager, server
    finally:
        server.shutdown()
        server.server_close()
        thread.join(5)


def turn(manager, text, expected_status="idle"):
    chat = manager.snapshot()["active_conversation_id"]
    manager.send(text, conversation_id=chat, mode_revision=1)
    with manager.session.changed:
        assert manager.session.changed.wait_for(lambda: manager.session.worker is None, timeout=15)
    state = manager.snapshot()
    assert state["status"] == expected_status, state["events"][-1]
    return state


def test_sdk_summary_is_consumed_and_tool_reads_beyond_the_summary_excerpt(workbench):
    manager, server = workbench
    turn(manager, ORIGINAL)
    turn(manager, "保留原文以备核对。")
    state = turn(manager, LOOKUP)

    summary_request = next(r for r in server.requests if r.get("response_format"))
    assert summary_request["stream"] is False and "tools" not in summary_request
    rows = json.loads(summary_request["messages"][-1]["content"])
    first = next(row for row in rows if row["ref"] == "m:0")
    assert first["truncated"] and MARKER not in first["text"]
    main = next(r for r in server.requests if r.get("stream") and r["messages"][-1]["content"] == LOOKUP)
    assert main["model"] == summary_request["model"] == "fixture-model"
    memory = next(m for m in main["messages"] if m["role"] == "assistant" and NOTE in (m.get("content") or ""))
    notes = json.loads(memory["content"].split("\n", 1)[1])
    assert {"ref": "m:0", "text": NOTE, "source_role": "user"} in notes
    assert any(t["function"]["name"] == "read_chat_history" for t in main["tools"])
    followup = server.requests[-1]["messages"]
    call = followup[-2]["tool_calls"][0]
    assert call["function"]["name"] == "read_chat_history" and call["id"] == followup[-1]["tool_call_id"]
    record = json.loads(followup[-1]["content"])["record"]
    assert record["ref"] == "m:0" and record["text"] == ORIGINAL[OFFSET:OFFSET + 1600]
    assert state["events"][-1]["text"] == "已回查原文。"
    assert manager.session.messages[0]["content"] == ORIGINAL


def test_sdk_503_summary_fallback_then_failed_main_request_can_resume(workbench):
    manager, server = workbench
    turn(manager, ORIGINAL)
    server.fail_summary = True
    state = turn(manager, "保留原文以备核对。")
    assert state["events"][-1]["text"] == "完成本轮。"
    summaries = [r for r in server.requests if r.get("response_format")]
    assert len(summaries) == 2 and not manager.session.context_checkpoints.get("do")

    server.fail_summary = False
    state = turn(manager, "让主请求返回 503", expected_status="error")
    assert "503" in state["events"][-1]["text"]
    failed = [r for r in server.requests if r.get("stream") and r["messages"][-1]["content"] == "让主请求返回 503"]
    assert len(failed) == 2
    assert manager.session.context_checkpoints["do"]
    state = turn(manager, "重试后继续处理")
    assert state["events"][-1]["text"] == "完成本轮。"
    assert manager.session.messages[0]["content"] == ORIGINAL
