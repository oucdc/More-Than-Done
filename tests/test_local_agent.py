from types import SimpleNamespace
import time

import pytest

from agent.agent_config import AgentConfigStore
from agent.local_agent import AgentSession
from config import Settings


def no_env_settings():
    return Settings(api_key="", model="test-model", base_url="https://example.invalid")


def tool_call(name, arguments="{}", call_id="call-1"):
    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(name=name, arguments=arguments),
    )


def assistant(content=None, tool_calls=None):
    return SimpleNamespace(content=content, tool_calls=tool_calls)


class FakeClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []

    def complete_tool_call(self, messages, *, tools, max_tokens):
        self.requests.append({"messages": list(messages), "tools": tools, "max_tokens": max_tokens})
        return self.responses.pop(0)


def make_session(tmp_path, responses, **config):
    store = AgentConfigStore(tmp_path / "agent.json", settings_loader=no_env_settings)
    base = {
        "workspace": str(tmp_path),
        "api_key": "test-key",
        "model": "test-model",
        "base_url": "https://example.invalid",
        "allow_read": True,
        "allow_write": False,
        "allow_shell": False,
        "confirm_write": True,
        "confirm_shell": True,
    }
    base.update(config)
    store.update(base)
    client = FakeClient(responses)
    session = AgentSession(store, client_factory=lambda _settings: client)
    return session, client, store


def wait_status(session, expected, timeout=5):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if session.status == expected:
            return session.snapshot()
        time.sleep(0.02)
    raise AssertionError(f"status {session.status!r} did not become {expected!r}")


def test_agent_reads_workspace_with_tool_and_finishes(tmp_path):
    (tmp_path / "notes.txt").write_text("hello", encoding="utf-8")
    session, client, _ = make_session(
        tmp_path,
        [
            assistant(tool_calls=[tool_call("list_dir")]),
            assistant(content="目录读取完成。"),
        ],
    )

    session.send("看看工作区里有什么")

    snapshot = wait_status(session, "idle")
    texts = [(event["kind"], event["text"]) for event in snapshot["events"]]
    assert ("tool_start", "调用 list_dir") in texts
    assert ("assistant", "目录读取完成。") in texts
    assert len(client.requests) == 2
    assert client.requests[0]["tools"]
    assert client.requests[0]["messages"][-1]["role"] == "user"
    assert client.requests[0]["messages"][-1]["content"] == "看看工作区里有什么"
    assert "notes.txt" in str(snapshot["events"])


@pytest.mark.parametrize("failure", [False, True])
def test_web_search_empty_or_failed_still_answers_with_status(tmp_path, monkeypatch, failure):
    from agent import web_search

    def search(query, *, cancel_event):
        if failure:
            raise web_search.WebSearchError("测试服务不可用。")
        return []

    monkeypatch.setattr(web_search, "search_web", search)
    session, client, _ = make_session(tmp_path, [assistant(content="未能核实。")])
    session.send("Python 官网最新版本公告", web_search=True)
    events = wait_status(session, "idle")["events"]
    assert any(e["kind"] == "web_search" and ("失败" if failure else "未找到") in e["text"] for e in events)
    result = client.requests[0]["messages"][-1]["content"]
    assert ('"status":"error"' if failure else '"status":"empty"') in result


def test_web_search_during_independent_exercise_and_review_is_rejected(tmp_path, monkeypatch):
    from agent import web_search

    monkeypatch.setattr(web_search, "search_web", lambda *_args, **_kwargs: pytest.fail("unexpected search"))
    session, client, _ = make_session(tmp_path, [])
    session.lesson.plan({"goal": "比较资料", "steps": [
        {"title": "练习", "task": "独立比较两份资料", "kind": "independent", "success_criteria": "说明差别"},
    ]})
    with pytest.raises(ValueError, match="独立练习"):
        session.send("找相关答案", web_search=True)
    session.lesson.submit("我的比较")
    with pytest.raises(ValueError, match="审阅"):
        session.send("帮我查证", web_search=True)
    assert not session.messages and not client.requests


def test_search_clarification_is_saved_without_a_lookup_or_a_second_answer(tmp_path, monkeypatch):
    from agent import web_search
    import json

    session, client, _ = make_session(tmp_path, [])
    clarification = "你想了解哪款游戏最近的赛季？"
    client.complete_json = lambda *args, **kwargs: json.dumps(
        {"query": "", "keep": [], "clarification": clarification}, ensure_ascii=False)
    monkeypatch.setattr(web_search, "search_web", lambda *args, **kwargs: pytest.fail("unscoped lookup"))
    session.messages.append({"role": "user", "content": "我最近在玩两款不同的游戏。"})
    session.send("最近呢", web_search=True)
    state = wait_status(session, "idle")
    assert not client.requests
    assert session.messages[-1] == {"role": "assistant", "content": clarification}
    assert state["events"][-1]["text"] == clarification


def test_cancelling_web_search_discards_late_sources(tmp_path, monkeypatch):
    import threading
    from agent import web_search

    started, release = threading.Event(), threading.Event()

    def search(_query, *, cancel_event):
        started.set()
        assert release.wait(5)
        return [{"title": "迟到结果", "url": "https://example.org", "snippet": ""}]

    monkeypatch.setattr(web_search, "search_web", search)
    session, client, _ = make_session(tmp_path, [])
    session.send("Python 官网最新版本公告", web_search=True)
    try:
        assert started.wait(5)
        session.cancel()
    finally:
        release.set()
    snapshot = wait_status(session, "idle")
    assert not client.requests and not any(e.get("sources") for e in snapshot["events"])
    assert not any("web_search" in message for message in session.messages)


def test_agent_write_waits_for_user_approval(tmp_path):
    session, client, _ = make_session(
        tmp_path,
        [
            assistant(tool_calls=[tool_call("write_file", '{"path":"out.txt","content":"written"}')]),
            assistant(content="文件已写入。"),
        ],
        allow_write=True,
    )

    session.send("写一个文件")
    snapshot = wait_status(session, "waiting_approval")

    assert snapshot["pending"]["tool"] == "write_file"
    assert not (tmp_path / "out.txt").exists()
    session.approve(snapshot["pending"]["id"], True)
    wait_status(session, "idle")
    assert (tmp_path / "out.txt").read_text(encoding="utf-8") == "written"
    assert any(event["kind"] == "tool_result" for event in session.snapshot()["events"])


def test_agent_rejects_write_and_keeps_model_loop_alive(tmp_path):
    session, client, _ = make_session(
        tmp_path,
        [
            assistant(tool_calls=[tool_call("write_file", '{"path":"out.txt","content":"no"}')]),
            assistant(content="写入被拒绝。"),
        ],
        allow_write=True,
    )

    session.send("写一个文件")
    snapshot = wait_status(session, "waiting_approval")
    session.approve(snapshot["pending"]["id"], False)
    snapshot = wait_status(session, "idle")

    assert not (tmp_path / "out.txt").exists()
    assert any(
        "拒绝" in event.get("result", "")
        for event in snapshot["events"]
        if event["kind"] == "tool_result"
    )
    assert any(event["text"] == "写入被拒绝。" for event in snapshot["events"])


def test_agent_read_denied_returns_tool_error(tmp_path):
    session, _, _ = make_session(
        tmp_path,
        [
            assistant(tool_calls=[tool_call("list_dir")]),
            assistant(content="读取被拒绝。"),
        ],
        allow_read=False,
    )

    session.send("看看目录")
    snapshot = wait_status(session, "idle")

    assert any(
        "读取权限" in event.get("result", "")
        for event in snapshot["events"]
        if event["kind"] == "tool_result"
    )


def test_agent_without_key_refuses_to_start(tmp_path):
    store = AgentConfigStore(tmp_path / "agent.json", settings_loader=no_env_settings)
    store.update({"workspace": str(tmp_path), "clear_api_key": True})
    session = AgentSession(store, client_factory=lambda _settings: object())

    with pytest.raises(ValueError, match="API Key"):
        session.send("hello")


def test_save_config_resets_conversation_and_keeps_key_secret(tmp_path):
    session, _, store = make_session(
        tmp_path,
        [assistant(content="done")],
    )
    session.send("hello")
    wait_status(session, "idle")
    assert session.snapshot()["events"]

    updated = session.save_config({
        "workspace": str(tmp_path),
        "api_key": "new-key",
        "allow_read": True,
        "allow_write": False,
        "allow_shell": False,
        "confirm_write": True,
        "confirm_shell": True,
    })

    assert updated["api_key_configured"] is True
    assert "new-key" not in str(session.snapshot())
    assert any("配置已保存" in event["text"] for event in session.snapshot()["events"])


def test_each_turn_refreshes_command_environment_without_exposing_key(tmp_path, monkeypatch):
    environment = {'shell': 'cmd.exe', 'python': 'first-python'}
    monkeypatch.setattr('agent.local_agent.describe_environment', lambda _: dict(environment))
    session, client, _ = make_session(tmp_path, [assistant(content='第一轮。'), assistant(content='第二轮。')])
    session.send('检查环境')
    wait_status(session, 'idle')
    environment['python'] = 'new-python'
    session.send('再检查环境')
    wait_status(session, 'idle')
    prompt = client.requests[-1]['messages'][0]['content']
    assert 'new-python' in prompt and 'first-python' not in prompt
    assert 'CMD' in prompt and 'test-key' not in prompt


def test_session_stop_interrupts_command_without_another_model_call(tmp_path):
    import json
    session, client, _ = make_session(tmp_path, [assistant(tool_calls=[tool_call('run_command', json.dumps({'command': 'python -u -c "import time; time.sleep(20)"'}))])], allow_shell=True, confirm_shell=False)
    session.send('运行可停止的检查')
    deadline = time.time() + 5
    while time.time() < deadline:
        if any(e['kind'] == 'tool_start' for e in session.snapshot()['events']):
            break
        time.sleep(.02)
    session.cancel()
    state = wait_status(session, 'idle')
    outcomes = [json.loads(e['result']) for e in state['events'] if e['kind'] == 'tool_result']
    assert outcomes and outcomes[-1]['cancelled'] is True
    assert len(client.requests) == 1


def test_cancelling_multi_tool_turn_completes_history_and_next_turn_works(tmp_path):
    import json
    session, client, store = make_session(tmp_path, [
        assistant(tool_calls=[tool_call("list_dir", call_id="first"), tool_call("list_dir", call_id="second")]),
        assistant(content="可以继续聊天"),
    ])
    original_emit = session.emit

    def cancel_after_first(kind, text, extra=None):
        original_emit(kind, text, extra)
        if kind == "tool_result" and extra["call_id"] == "first":
            session.cancel_event.set()

    session.emit = cancel_after_first
    session.send("读取两次")
    wait_status(session, "idle")
    results = [m for m in session.messages if m["role"] == "tool"]
    assert [m["tool_call_id"] for m in results] == ["first", "second"]
    assert json.loads(results[1]["content"])["cancelled"]
    assert len([e for e in session.events if e["kind"] == "tool_start"]) == 1
    assert len(client.requests) == 1
    session.send("继续聊天")
    wait_status(session, "idle")
    assert session.messages[-1]["content"] == "可以继续聊天"
    tool_results = [m["tool_call_id"] for m in client.requests[-1]["messages"] if m["role"] == "tool"]
    assert tool_results == ["first", "second"]
