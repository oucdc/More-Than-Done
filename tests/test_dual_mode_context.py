import json
import threading
from types import SimpleNamespace

import pytest

from agent.agent_config import AgentConfigStore
from agent.artifacts import capture_artifacts
from agent.context_manager import ContextBudgetError, ContextManager, HISTORY_TOOL
from agent.conversations import ConversationStore, ConversationStoreError
from agent.local_agent import AgentSession
from agent.workspace import WorkspaceManager
from config import Settings


def reply(name=None, arguments=None, text=""):
    calls = [] if name is None else [{"id": f"call-{name}", "function": {
        "name": name, "arguments": json.dumps(arguments, ensure_ascii=False),
    }}]
    return SimpleNamespace(content=text, tool_calls=calls)


def finish(session):
    worker = session.worker
    if worker:
        worker.join(5)
        assert not worker.is_alive()
    assert session.status == "idle", session.events[-4:]


def make_manager(tmp_path, client):
    config = AgentConfigStore(tmp_path / "settings.json", settings_loader=lambda: Settings(api_key="", model="fake"))
    config.update({"api_key": "fake-test-only", "permission_mode": "request"})
    store = ConversationStore(tmp_path / "conversations.json")
    session = AgentSession(config, client_factory=lambda _: client)
    return WorkspaceManager(config, store, session)


def test_large_chat_attachments_keep_the_question_and_can_be_read_in_pages():
    history = [{"role": "user", "content": "请比较材料", "attachments": [
        {"name": f"材料{i}.txt", "content": f"原文{i}" + "字" * 19_997} for i in range(3)
    ]}]
    context = ContextManager(history, {}, mode="do")
    options = {"output_tokens": 1024, "client": None, "cancel_event": threading.Event(), "on_compacting": lambda _: None}
    request = context.build([], tools=[HISTORY_TOOL], **options)
    content = request[-1]["content"]
    assert set(request[-1]) == {"role", "content"}
    assert "请比较材料" in content and "材料2.txt" in content and "m:0" in content
    assert "原文0" not in content
    page = context.read_history(ref="m:0")
    assert "原文0" in page["record"]["text"] and page["next_offset"] == 1600
    assert len(history[0]["attachments"][0]["content"]) == 20_000

    protected = context.build([], tools=[], include_memory=False, **options)
    assert "正文因上下文预算省略" in protected[-1]["content"]
    assert "read_chat_history" not in protected[-1]["content"]


def test_modes_restore_without_clearing_help_or_replaying_writes(tmp_path):
    workspace = tmp_path / "work"
    workspace.mkdir()
    calls = []

    class Client:
        def complete_tool_call(self, messages, *, tools, max_tokens):
            calls.append((messages, {tool["function"]["name"] for tool in tools}))
            if len(calls) == 1:
                return reply("update_task_plan", {"goal": "制作结果", "steps": [
                    {"title": "写入结果", "status": "in_progress"}], "acceptance": ["存在结果文件"]})
            if len(calls) == 2:
                return reply("write_file", {"path": "result.txt", "content": "AI 生成的演示"})
            return reply(text="结果已经写入 result.txt。")

    manager = make_manager(tmp_path, Client())
    session = manager.session
    state = manager.create_project({"workspace": str(workspace)})
    chat = state["active_conversation_id"]
    session.lesson.plan({"goal": "学习", "steps": [{"title": "自己尝试", "kind": "independent",
                                                       "task": "示例任务", "success_criteria": "说明理由"}]})
    session.lesson.submit("这是我之前的尝试")
    pending = session.lesson.context()["submission"]
    session.emit("choice_question", "选一个", {"options": ["甲", "乙"]})
    question_id = manager.snapshot()["active_question_id"]
    state = manager.set_mode("do", conversation_id=chat, mode_revision=0)
    assert state["agent_mode"] == "do" and state["config"]["permission_mode"] == "request"
    assert state["active_question_id"] is None
    with pytest.raises(RuntimeError, match="模式已切换"):
        manager.send("过期请求", conversation_id=chat, mode_revision=0)
    with pytest.raises(RuntimeError, match="已不是"):
        manager.answer_choice(question_id, conversation_id=chat, option_index=0, mode_revision=1)
    with pytest.raises(RuntimeError, match="带我学会"):
        manager.submit_attempt("不能覆盖旧尝试", conversation_id=chat)

    manager.send("继续", conversation_id=chat, mode_revision=1)
    with session.changed:
        assert session.changed.wait_for(lambda: session.pending is not None, timeout=5)
        approval = session.pending["id"]
    assert not (workspace / "result.txt").exists()
    with pytest.raises(RuntimeError, match="仍在运行"):
        manager.set_mode("teach", conversation_id=chat, mode_revision=1)
    manager.approve(approval, True)
    finish(session)
    assert (workspace / "result.txt").read_text(encoding="utf-8") == "AI 生成的演示"
    assert all("review_learning_attempt" not in tools for _, tools in calls)
    assert all("当前教学记录" not in str(messages) for messages, _ in calls)
    assert manager.snapshot()["task"]["operations"][-1]["status"] == "success"
    assert session.lesson.context()["submission"]["text"] == pending["text"]
    assert session.lesson.context()["submission"]["answer_viewed"]

    recovered = make_manager(tmp_path, Client())
    assert recovered.snapshot()["agent_mode"] == "do"
    assert recovered.snapshot()["task"]["operations"][-1]["status"] == "success"
    state = recovered.set_mode("teach", conversation_id=chat, mode_revision=1)
    assert state["lesson"]["pending_review"] and not state["lesson"]["mastery_verified"]
    assert state["mode_revision"] == 2
    assert recovered.new_conversation()["agent_mode"] == "teach"
    assert len(calls) == 3


def test_mode_switch_save_failure_keeps_live_mode(tmp_path, monkeypatch):
    manager = make_manager(tmp_path, None)
    initial = manager.create_project({"workspace": str(tmp_path)})

    def fail(_):
        raise ConversationStoreError("模拟写入失败")

    monkeypatch.setattr(manager.conversation_store, "save", fail)
    with pytest.raises(ConversationStoreError):
        manager.set_mode("do", conversation_id=initial["active_conversation_id"], mode_revision=0)
    assert manager.session.agent_mode == "teach"
    assert manager.session.mode_revision == 0


def test_large_submission_is_read_from_snapshot_within_a_smaller_budget(tmp_path):
    workspace = tmp_path / "work"
    workspace.mkdir()
    original = "已冻结的作品" * 3000
    path = workspace / "work.txt"
    path.write_text(original, encoding="utf-8")

    class Reviewer:
        def complete_tool_call(self, messages, *, tools, max_tokens):
            lesson = json.loads(messages[1]["content"].split("\n", 1)[1])
            artifact = lesson["submission"]["artifacts"][0]
            assert artifact["content_truncated"] and not artifact["content"]
            assert "read_submission_artifact" in {tool["function"]["name"] for tool in tools}
            if messages[-1]["role"] == "user":
                return reply("read_submission_artifact", {"index": 0, "offset": 1400})
            result = json.loads(messages[-1]["content"])
            assert result["content"] == original[1400:2800]
            assert result["hash"] == artifact["hash"] and result["next_offset"] == 2800
            return reply("review_learning_attempt", {"submission_id": lesson["submission"]["id"],
                         "correctness": "uncertain", "reasoning_quality": "unavailable",
                         "evidence": "仅查阅部分作品。", "feedback": "仍需核对其他部分。"})

    manager = make_manager(tmp_path, Reviewer())
    state = manager.create_project({"workspace": str(workspace)})
    manager.save_config({"context_window": 20_000})
    manager.session.lesson.plan({"goal": "完成作品", "steps": [{"title": "提交作品", "kind": "guided",
                                                                  "task": "提交观察", "success_criteria": "原文与观察吻合"}]})
    config = manager.session.load_config()
    manager.session.lesson.submit("说明", artifacts=capture_artifacts(config, ["work.txt"]))
    path.write_text("提交后已改", encoding="utf-8")
    manager.send("请审阅作答", conversation_id=state["active_conversation_id"])
    finish(manager.session)
    lesson = manager.session.lesson.public()
    assert not lesson["pending_review"] and not lesson["mastery_verified"]


def test_compaction_preserves_latest_request_and_original_lookup():
    from copy import deepcopy

    history = [{"role": "user", "content": "保留原文件。"}, {"role": "assistant", "content": "历史" * 2200},
               {"role": "user", "content": "请处理数据。"}, {"role": "assistant", "content": "信息" * 600},
               {"role": "user", "content": "最新要求，输出 CSV。"}]
    original = deepcopy(history)
    checkpoints = {}
    statuses = []

    class Summarizer:
        def summarize_context(self, messages, *, max_tokens, cancel_event):
            records = json.loads(messages[-1]["content"])
            assert records[0]["ref"] == "m:0"
            return json.dumps({"notes": [{"ref": "m:0", "text": "用户要求保留原文件。"}]})

    context = ContextManager(history, checkpoints, mode="do", window=16_000)
    messages = context.build([], tools=[], output_tokens=1000, client=Summarizer(), cancel_event=threading.Event(), on_compacting=statuses.append)
    assert statuses == [True, False]
    assert history == original and messages[-1] == original[-1]
    assert "用户要求保留原文件" in messages[0]["content"]
    assert context.read_history(ref="m:0")["record"]["text"] == "保留原文件。"
    assert checkpoints["do"][0]["end"] == 2
    assert ContextManager(history, checkpoints, mode="teach")._chunks() == []
    history[0]["content"] = "模拟历史已经变化"
    assert context._chunks() == []


def test_failed_summary_keeps_tool_pairs_and_error_facts():
    history = [{"role": "user", "content": "历史" * 2400}, {"role": "assistant", "content": "历史" * 2600},
               {"role": "user", "content": "继续检查。"}, {"role": "assistant", "tool_calls": [
                   {"id": "x", "type": "function", "function": {"name": "run_command", "arguments": "{}"}}]},
               {"role": "tool", "tool_call_id": "x", "content": json.dumps({"ok": False, "returncode": 7, "stderr": "x" * 20_000})}]
    checkpoints = {}

    class InvalidSummary:
        def summarize_context(self, *args, **kwargs):
            return '{"notes":[{"ref":"m:99","text":"错误引用"}]}'

    manager = ContextManager(history, checkpoints, mode="do", window=10_000)
    request = manager.build([], tools=[], output_tokens=1000, client=InvalidSummary(), cancel_event=threading.Event(), on_compacting=lambda _: None)
    assert checkpoints == {}
    assert request[-1]["tool_call_id"] == request[-2]["tool_calls"][0]["id"]
    assert json.loads(request[-1]["content"])["returncode"] == 7
    assert json.loads(request[-1]["content"])["ok"] is False
    assert "x" * 100 not in request[-1]["content"]
    latest = ContextManager([{"role": "user", "content": "长" * 5000}], {}, mode="teach", window=8192)
    with pytest.raises(ContextBudgetError, match="超出上下文预算"):
        latest.build([], tools=[], output_tokens=1000, client=None, cancel_event=threading.Event(), on_compacting=lambda _: None)


def test_doing_model_receives_current_history_lookup_result():
    history = [{"role": "user", "content": "查之前的要求。"},
               {"role": "assistant", "tool_calls": [{"id": "history", "type": "function", "function": {
                   "name": "read_chat_history", "arguments": '{}'}}]},
               {"role": "tool", "tool_call_id": "history", "content": "找到旧约束"}]
    manager = ContextManager(history, {}, mode="do")
    messages = manager.build([], tools=[], output_tokens=1000, client=None, cancel_event=threading.Event(), on_compacting=lambda _: None)
    assert messages == history


def test_independent_step_blocks_batched_write_and_hint_preserves_restriction(tmp_path):
    writes = {"path": "answer.txt", "content": "演示"}
    step = {"title": "独立归纳", "kind": "independent", "task": "归纳观点", "success_criteria": "解释依据"}
    menus = []

    class Tutor:
        def complete_tool_call(self, messages, *, tools, max_tokens):
            menus.append({tool["function"]["name"] for tool in tools})
            if len(menus) == 1:
                plan = reply("plan_learning", {"goal": "总结文章", "steps": [step]})
                plan.tool_calls.extend(reply("write_file", writes).tool_calls)
                return plan
            if len(menus) == 4:
                return reply("write_file", writes)
            return reply(text="请说明你的判断。")

    manager = make_manager(tmp_path, Tutor())
    state = manager.create_project({"workspace": str(tmp_path)})
    manager.save_config({"permission_mode": "full"})
    target = {"conversation_id": state["active_conversation_id"], "mode_revision": 0}
    manager.send("安排独立练习", **target)
    finish(manager.session)
    assert not (tmp_path / "answer.txt").exists()
    assert "当前模式或步骤不允许" in str(manager.session.messages)
    manager.teaching_action("hint", **target)
    finish(manager.session)
    assert not {"write_file", "run_command", "ask_user_choice", "read_chat_history"} & menus[2]
    manager.teaching_action("demonstrate", **target)
    finish(manager.session)
    assert "write_file" in menus[3] and "read_chat_history" not in menus[3]
    assert (tmp_path / "answer.txt").read_text(encoding="utf-8") == "演示"
    assert manager.snapshot()["lesson"]["current_step"]["answer_viewed"]


def test_do_mode_file_read_does_not_change_paused_review_observations(tmp_path):
    class Reader:
        def complete_tool_call(self, messages, **kwargs):
            if messages[-1]["role"] == "user":
                return reply("read_file", {"path": "notes.txt"})
            return reply(text="已读取。")

    manager = make_manager(tmp_path, Reader())
    chat = manager.create_project({"workspace": str(tmp_path)})["active_conversation_id"]
    (tmp_path / "notes.txt").write_text("无关任务素材", encoding="utf-8")
    manager.session.lesson.plan({"goal": "研读", "steps": [{"title": "报告观察", "kind": "independent",
                                "task": "描述结果", "success_criteria": "有依据"}]})
    manager.session.lesson.submit("之前的回答")
    submitted = manager.session.lesson.context()["submission"]
    manager.set_mode("do", conversation_id=chat, mode_revision=0)
    manager.send("读取另一个任务的笔记。", conversation_id=chat, mode_revision=1)
    finish(manager.session)
    assert manager.snapshot()["task"]["operations"][-1]["status"] == "success"
    state = manager.set_mode("teach", conversation_id=chat, mode_revision=1)
    assert state["lesson"]["observations"] == []
    assert manager.session.lesson.context()["submission"] == submitted


def test_failed_pre_write_checkpoint_preserves_independent_evidence(tmp_path, monkeypatch):
    class Writer:
        def complete_tool_call(self, messages, **kwargs):
            return reply("write_file", {"path": "result.txt", "content": "演示"})

    manager = make_manager(tmp_path, Writer())
    chat = manager.create_project({"workspace": str(tmp_path)})["active_conversation_id"]
    manager.save_config({"permission_mode": "full"})
    manager.session.lesson.plan({"goal": "练习", "steps": [{"title": "尝试", "kind": "independent",
                                "task": "分析材料", "success_criteria": "引用依据"}]})
    manager.session.lesson.submit("之前提交的原始答案")
    manager.set_mode("do", conversation_id=chat, mode_revision=0)
    before = manager.session.lesson.export()
    store = manager.conversation_store
    save = store.save

    def fail_before_effect(document):
        operations = document["conversations"][0]["task"]["operations"]
        if operations and operations[-1].get("started"):
            raise ConversationStoreError("模拟操作检查点写入失败")
        save(document)

    monkeypatch.setattr(store, "save", fail_before_effect)
    manager.send("写入测试文件", conversation_id=chat, mode_revision=1)
    with manager.session.changed:
        assert manager.session.changed.wait_for(lambda: manager.session.worker is None, timeout=5)
    state = manager.snapshot()
    assert state["status"] == "error" and not (tmp_path / "result.txt").exists()
    assert state["task"]["operations"][-1]["status"] == "not_started"
    assert manager.session.lesson.export() == before
    assert make_manager(tmp_path, None).snapshot()["task"]["operations"][-1]["status"] == "not_started"


def test_old_conversation_defaults_to_teaching_and_keeps_original_evidence(tmp_path):
    manager = make_manager(tmp_path, None)
    chat = manager.create_project({"workspace": str(tmp_path)})["active_conversation_id"]
    store = manager.conversation_store
    document = store.load()
    old = document["conversations"][0]
    for field in ("agent_mode", "mode_revision", "task", "context_checkpoints"):
        del old[field]
    old["messages"] = [{"role": "user", "content": "之前的作答"}]
    old["events"] = [{"id": 1, "kind": "user", "text": "之前的作答", "time": "10:00"}]
    manager.session.lesson.plan({"goal": "观察", "steps": [{"title": "解释", "kind": "guided",
                                "task": "说明原因", "success_criteria": "说明依据"}]})
    manager.session.lesson.submit("原始证据")
    old["lesson"] = manager.session.lesson.export()
    store.save(document)
    before = store.path.read_bytes()
    current = make_manager(tmp_path, None)
    state = current.snapshot()
    assert state["agent_mode"] == "teach" and state["mode_revision"] == 0 and state["lesson"]["pending_review"]
    assert store.path.read_bytes() == before
    current.set_mode("do", conversation_id=chat, mode_revision=0)
    restored = make_manager(tmp_path, None)
    assert restored.snapshot()["agent_mode"] == "do"
    assert restored.session.messages == old["messages"] and restored.session.lesson.export() == old["lesson"]
