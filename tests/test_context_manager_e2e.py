import json
import threading
from copy import deepcopy
from types import SimpleNamespace

from agent.agent_config import AgentConfigStore
from agent.context_manager import ContextManager
from agent.conversations import ConversationStore
from agent.local_agent import AgentSession
from agent.workspace import WorkspaceManager
from config import Settings


def tool_call(name, call_id, arguments):
    return {"type": "function", "id": call_id,
            "function": {"name": name, "arguments": json.dumps(arguments, ensure_ascii=False)}}


def build(context, client=None):
    return context.build([], tools=[], output_tokens=1024, client=client,
                         cancel_event=threading.Event(), on_compacting=lambda _: None)


def test_search_sources_fit_small_budget_and_are_hidden_during_assessment():
    sources = [{"title": f"第{i}份公告", "url": f"https://example.org/{i}",
                "snippet": f"摘要{i}" + "文" * 800} for i in range(5)]
    history = [{"role": "user", "content": "公开公告有何更新？",
                "web_search": {"status": "ok", "searched_at": "2026-12-03", "sources": sources}}]
    context = ContextManager(history, {}, mode="teach", window=8192)
    result = build(context)
    assert sources[0]["url"] in result[-1]["content"]
    assert sources[-1]["url"] not in result[-1]["content"] and "部分来源" in result[-1]["content"]
    assert len(json.dumps(result, ensure_ascii=False).encode()) < context.input_limit(1024)
    assert len(history[0]["web_search"]["sources"]) == 5
    assessment = context.build([], tools=[], output_tokens=1024, client=None, cancel_event=threading.Event(),
                               on_compacting=lambda _: None, include_memory=False)
    assert assessment == [{"role": "user", "content": "公开公告有何更新？"}]


def test_workspace_long_conversation_checkpoint_lookup_restart_and_independent_step(tmp_path):
    correction = "更正，成品的列名必须保留“潮位”。"
    tail = "附加约束：保留材料顺序。"
    summaries = []

    class Client:
        def summarize_context(self, messages, **kwargs):
            records = json.loads(messages[-1]["content"])
            summaries.append(records)
            return json.dumps({"notes": [{"ref": records[0]["ref"], "text": "阶段材料已记录。"}]})

        def complete_tool_call(self, messages, *, tools, max_tokens):
            latest = messages[-1]
            text = "收到。"
            if latest["content"] == "给我一段长材料。":
                text = "历史资料" * 3500
            elif latest["content"] == "核对列名。":
                assert any(item.get("content") == correction for item in messages)
                assert any(item.get("role") == "assistant" and "历史摘要" in (item.get("content") or "")
                           for item in messages)
            elif latest["content"] == "查阅原始更正。":
                assert "read_chat_history" in {item["function"]["name"] for item in tools}
                return SimpleNamespace(content="", tool_calls=[tool_call("read_chat_history", "lookup", {"ref": "m:2"})])
            elif latest["role"] == "tool":
                record = json.loads(latest["content"])["record"]
                assert record["ref"] == "m:2" and record["text"] == correction
                text = "已核对原始更正。"
            elif latest["content"] == "我自己试一次。":
                assert "read_chat_history" not in {item["function"]["name"] for item in tools}
                assert all(correction not in (item.get("content") or "") and "阶段材料已记录" not in (item.get("content") or "")
                           for item in messages)
            return SimpleNamespace(content=text, tool_calls=[])

    def open_workspace():
        config = AgentConfigStore(tmp_path / "settings.json", settings_loader=lambda: Settings(api_key="", model="fake"))
        config.update({"api_key": "local-test-only", "permission_mode": "request", "context_window": 24_000})
        store = ConversationStore(tmp_path / "conversations.json")
        return WorkspaceManager(config, store, AgentSession(config, client_factory=lambda _: Client()))

    manager = open_workspace()
    workspace = tmp_path / "project"
    workspace.mkdir()
    chat = manager.create_project({"workspace": str(workspace)})["active_conversation_id"]
    manager.set_mode("do", conversation_id=chat, mode_revision=0)

    def send(text):
        manager.send(text, conversation_id=chat)
        worker = manager.session.worker
        if worker:
            worker.join(5)
            assert not worker.is_alive()
        assert manager.session.status == "idle", manager.session.events[-4:]

    send("根据以下材料整理表格。" + "x" * 2200 + tail)
    send(correction)
    for index in range(17):
        send(f"普通进展 {index}")
    send("给我一段长材料。")
    send("核对列名。")
    assert summaries and summaries[0][0]["ref"] == "m:0" and tail in summaries[0][0]["text"]
    checkpoint = deepcopy(manager.session.context_checkpoints)
    assert checkpoint["do"][0]["start"] == 0
    originals = deepcopy(manager.session.messages)
    manager = open_workspace()
    assert manager.snapshot()["active_conversation_id"] == chat
    assert manager.session.context_checkpoints == checkpoint and manager.session.messages == originals
    send("查阅原始更正。")
    assert manager.session.messages[-1]["content"] == "已核对原始更正。"
    manager.set_mode("teach", conversation_id=chat, mode_revision=1)
    manager.session.lesson.plan({"goal": "独立整理材料", "steps": [
        {"title": "独立练习", "kind": "independent", "task": "完成新任务", "success_criteria": "说明选择"}]})
    send("我自己试一次。")
    assert manager.session.messages[-1]["content"] == "收到。"


def test_lookup_pages_entire_stored_result_and_call_without_arguments():
    label = "远处的观测值"
    result = json.dumps({"content": "a" * 105_000 + label}, ensure_ascii=False)
    history = [{"role": "assistant", "tool_calls": [tool_call("read_file", "read", {"path": "输入参数仅内部可见"})]},
               {"role": "tool", "tool_call_id": "read", "content": result},
               {"role": "assistant", "tool_calls": [tool_call("review_learning_attempt", "review", {})]},
               {"role": "tool", "tool_call_id": "review", "content": "教学专用工具内容"}]
    manager = ContextManager(history, {}, mode="do")
    call = manager.read_history(ref="m:0")["record"]
    assert json.loads(call["text"])["tools"] == ["read_file"] and "输入参数" not in call["text"]
    first = manager.read_history(ref="m:1", offset=99_200)
    assert first["record"]["text"] == result[99_200:100_800] and first["next_offset"] == 100_800
    final = manager.read_history(ref="m:1", offset=104_000)
    assert final["record"]["text"] == result[104_000:] and final["next_offset"] is None
    assert manager.read_history(query=label)["records"][0]["ref"] == "m:1"
    assert not manager.read_history(query="输入参数")["records"]
    assert not manager.read_history(query="教学专用")["records"]


def test_partial_summary_keeps_attributed_notes_and_unquoted_user_corrections():
    history = [{"role": "user", "content": f"要求 {index}"} for index in range(20)]
    history.extend([{"role": "user", "content": "引入较长材料"}, {"role": "assistant", "content": "材料" * 3500},
                    {"role": "user", "content": "新请求"}])

    class Verbose:
        def summarize_context(self, messages, **kwargs):
            rows = json.loads(messages[-1]["content"])
            return json.dumps({"notes": [{"ref": row["ref"], "text": "来源说明" * 80} for row in rows[:12]]})

    manager = ContextManager(history, {}, mode="do", window=16_000)
    request = build(manager, Verbose())
    summary = next(item for item in request if "历史摘要" in item["content"])
    notes = json.loads(summary["content"].split("\n", 1)[1])
    assert summary["role"] == "assistant" and 0 < len(notes) < 12
    assert notes[0]["source_role"] == "user" and history[15] in request and request[-1] == history[-1]


def test_many_current_batches_preserve_recent_and_interrupted_calls_after_summary_failure():
    history = [{"role": "user", "content": "旧请求"},
               {"role": "assistant", "tool_calls": [tool_call("run_command", "unfinished", {})]},
               {"role": "user", "content": "继续检查"}]
    for index in range(25):
        call_id = f"inspect-{index}"
        history.extend([{"role": "assistant", "tool_calls": [tool_call("read_file", call_id, {})]},
                        {"role": "tool", "tool_call_id": call_id,
                         "content": json.dumps({"ok": True, "content": "过长结果" * 300})}])
    original = deepcopy(history)

    class Failed:
        def summarize_context(self, messages, **kwargs):
            return "未生成有效摘要。"

    manager = ContextManager(history, {}, mode="do", window=9000)
    request = build(manager, Failed())
    assert manager.checkpoints == {} and original == history
    assert "继续检查" in [item.get("content") for item in request]
    calls = [call["id"] for item in request for call in item.get("tool_calls", [])]
    results = [item for item in request if item["role"] == "tool"]
    assert calls == [item["tool_call_id"] for item in results]
    assert calls[0] == "unfinished" and json.loads(results[0]["content"])["outcome_unknown"]
    assert calls[-1] == "inspect-24" and json.loads(results[-1]["content"])["ok"]
