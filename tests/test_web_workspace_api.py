import json
import threading
import time
from contextlib import contextmanager
from types import SimpleNamespace
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from agent.agent_config import AgentConfigStore
from agent.conversations import ConversationStore
from agent.local_agent import AgentSession
from agent.workspace import WorkspaceManager
from config import Settings
import web_ui


def no_env_settings():
    return Settings(api_key="", model="test-model", base_url="https://example.invalid")


class FakeClient:
    def complete_tool_call(self, messages, *, tools, max_tokens):
        return SimpleNamespace(content="工作区完成。", tool_calls=None)


def request(base, path, *, method="GET", payload=None):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    req = Request(
        base + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(req, timeout=10) as response:
            return response.status, response.read().decode("utf-8")
    except HTTPError as exc:
        return exc.code, exc.read().decode("utf-8")


def test_chat_attachments_reach_both_modes_and_stay_in_chat_history(tmp_path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    notes = workspace / "notes.txt"
    notes.write_text("工作区附件正文", encoding="utf-8")
    (workspace / ".env").write_text("DEEPSEEK_API_KEY=example", encoding="utf-8")
    config = AgentConfigStore(tmp_path / "agent_config.json", settings_loader=no_env_settings)
    config.update({"workspace": str(workspace), "api_key": "test-only"})
    conversations = ConversationStore(tmp_path / "conversations.json")
    server = web_ui.MoreThanDoneHTTPServer(("127.0.0.1", 0), object(), config_store=config, conversation_store=conversations)
    state = server.workspace.create_project({"workspace": str(workspace)})
    conversation_id = state["active_conversation_id"]
    received = []

    class AttachmentClient(FakeClient):
        def complete_tool_call(self, messages, *, tools, max_tokens):
            received.append(messages)
            return super().complete_tool_call(messages, tools=tools, max_tokens=max_tokens)

    server.agent.client_factory = lambda _settings: AttachmentClient()
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    target = {"conversation_id": conversation_id, "mode_revision": 0}
    chat = {**target, "message": "比较两个附件"}

    def wait_for_turn():
        worker = server.agent.worker
        if worker is not None:
            worker.join(5)
            assert not worker.is_alive()
        assert server.agent.snapshot()["status"] == "idle"

    try:
        status, body = request(base, f"/api/workspace/attachment-paths?q=notes&conversation_id={conversation_id}")
        assert status == 200 and json.loads(body)["paths"] == ["notes.txt"]
        status, body = request(base, f"/api/workspace/attachment-paths?conversation_id={conversation_id}")
        assert status == 200 and json.loads(body)["paths"] == ["notes.txt"]
        status, _ = request(base, "/api/workspace/chat", method="POST", payload={**chat, "attachments": [{"path": ".env"}]})
        assert status == 400 and not received
        status, _ = request(base, "/api/workspace/chat", method="POST", payload={**chat, "attachments": [
            {"path": "notes.txt"}, {"name": "picked.md", "content": "本机附件正文"},
        ]})
        assert status == 200
        wait_for_turn()
        teach, = received
        assert "你是导师" in teach[0]["content"]
        assert set(teach[-1]) == {"role", "content"}
        assert "工作区附件正文" in teach[-1]["content"] and "本机附件正文" in teach[-1]["content"]

        status, body = request(base, "/api/workspace/mode", method="POST", payload={**target, "mode": "do"})
        assert status == 200 and json.loads(body)["mode_revision"] == 1
        payload = {**target, "message": "整理附件", "attachments": [{"path": "notes.txt"}]}
        status, body = request(base, "/api/workspace/chat", method="POST", payload=payload)
        assert status == 409 and "模式已切换" in body and len(received) == 1
        notes.write_text("重新读取的文件内容", encoding="utf-8")
        status, _ = request(base, "/api/workspace/chat", method="POST", payload={**payload, "mode_revision": 1})
        assert status == 200
        wait_for_turn()
        assert "当前是做事模式" in received[1][0]["content"]
        assert "重新读取的文件内容" in received[1][-1]["content"]
        saved = conversations.load()["conversations"][0]
        assert saved["title"] == chat["message"]
        assert saved["lesson"]["attempts"] == []
        user_message = next(message for message in saved["messages"] if message["role"] == "user")
        assert user_message["attachments"] == [{"name": "notes.txt", "content": "工作区附件正文"},
                                                {"name": "picked.md", "content": "本机附件正文"}]
        display = next(event["text"] for event in saved["events"] if event["kind"] == "user")
        assert "notes.txt" in display and "picked.md" in display and "附件正文" not in display
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_workspace_page_and_api_flow(tmp_path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    second = tmp_path / "second"
    second.mkdir()
    config_store = AgentConfigStore(tmp_path / "agent_config.json", settings_loader=no_env_settings)
    config_store.update({
        "workspace": str(workspace),
        "api_key": "workspace-test-key",
        "model": "deepseek-flash",
        "base_url": "https://example.invalid",
        "reasoning_level": "medium",
    })
    conversation_store = ConversationStore(tmp_path / "conversations.json")
    server = web_ui.MoreThanDoneHTTPServer(
        ("127.0.0.1", 0),
        object(),
        config_store=config_store,
        conversation_store=conversation_store,
    )
    server.agent.client_factory = lambda _settings: FakeClient()
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        status, body = request(base, "/workspace")
        assert status == 200
        assert "带我学会" in body and "帮我完成" in body
        assert "学习导航" in body
        assert "提交我的尝试" in body
        assert "项目" in body
        status, body = request(base, "/workspace-assets/workspace.js")
        assert status == 200
        assert "/api/workspace/state" in body

        status, body = request(base, "/api/workspace/state")
        assert status == 200
        state = json.loads(body)
        assert state["projects"] == [] and state["active_project"] is None
        assert state["active_conversation_id"] is None and state["events"] == []
        assert state["config"].get("workspace") in (None, "")
        status, body = request(base, "/api/workspace/chat", method="POST", payload={"message": "不应访问旧目录"})
        assert status == 400 and "请先创建或选择项目" in body
        status, body = request(base, "/api/workspace/config", method="POST", payload={"model": "deepseek-chat"})
        assert status == 200 and json.loads(body)["projects"] == []
        status, body = request(base, "/api/workspace/project", method="POST", payload={"name": "第一个项目", "workspace": str(workspace)})
        assert status == 200
        state = json.loads(body)
        assert len(state["projects"]) == 1
        assert state["active_project"]["workspace"] == str(workspace.resolve())
        assert state["config"]["reasoning_level"] == "medium"
        assert "workspace-test-key" not in body
        assert state["environment"]["shell"]
        assert "python_source" in state["environment"]
        first_conversation = state["active_conversation_id"]

        status, body = request(
            base,
            "/api/workspace/config",
            method="POST",
            payload={"model": "deepseek-chat", "reasoning_level": "high"},
        )
        assert status == 200
        state = json.loads(body)
        assert state["config"]["model"] == "deepseek-chat"
        assert state["config"]["reasoning_level"] == "high"

        status, body = request(
            base,
            "/api/workspace/project",
            method="POST",
            payload={"name": "第二项目", "workspace": str(second)},
        )
        assert status == 200
        state = json.loads(body)
        assert len(state["projects"]) == 2
        assert state["active_project"]["workspace"] == str(second.resolve())

        status, body = request(
            base,
            "/api/workspace/chat",
            method="POST",
            payload={"message": "开始工作", "conversation_id": state["active_conversation_id"]},
        )
        assert status == 200
        deadline = time.time() + 5
        while time.time() < deadline:
            status, body = request(base, "/api/workspace/state")
            state = json.loads(body)
            if state["status"] == "idle":
                break
            time.sleep(0.03)
        assert state["status"] == "idle"
        assert any(event["kind"] == "assistant" and event["text"] == "工作区完成。" for event in state["events"])
        assert state["active_conversation"]["title"] == "开始工作"
        assert "workspace-test-key" not in body

        status, body = request(
            base,
            "/api/workspace/select-conversation",
            method="POST",
            payload={"id": first_conversation},
        )
        assert status == 200
        state = json.loads(body)
        assert state["active_conversation_id"] == first_conversation

        status, body = request(base, "/api/workspace/edit-conversation", method="POST", payload={"id": first_conversation, "action": "rename", "value": "新名称"})
        assert status == 200 and json.loads(body)["active_conversation"]["title"] == "新名称"
        status, body = request(base, "/api/workspace/edit-conversation", method="POST", payload={"id": first_conversation, "action": "pin", "value": True})
        assert status == 200 and json.loads(body)["active_conversation"]["pinned"]
        status, body = request(base, "/api/workspace/edit-conversation", method="POST", payload={"id": first_conversation, "action": "archive", "value": True})
        assert status == 200 and json.loads(body)["archived_conversations"][0]["id"] == first_conversation
        status, body = request(base, "/api/workspace/edit-conversation", method="POST", payload={"id": first_conversation, "action": "archive", "value": False})
        assert status == 200 and not json.loads(body)["archived_conversations"]
        status, body = request(base, "/api/workspace/select-conversation", method="POST", payload={"id": first_conversation})
        state = json.loads(body)
        assert status == 200 and state["active_conversation_id"] == first_conversation

        status, body = request(base, "/api/workspace/delete-conversation", method="POST", payload={"id": first_conversation})
        assert status == 200
        deleted = json.loads(body)
        assert all(chat["id"] != first_conversation for chat in deleted["conversations"])
        assert deleted["active_project_id"] == state["active_project_id"]
        assert deleted["active_conversation_id"] != first_conversation
        status, body = request(base, "/api/workspace/delete-conversation", method="POST", payload={"id": first_conversation})
        assert status == 400 and "已被删除" in body
        for project in deleted["projects"]:
            status, body = request(base, "/api/workspace/edit-project", method="POST", payload={"id": project["id"], "action": "delete"})
            assert status == 200
        status, body = request(base, "/api/workspace/state")
        empty = json.loads(body)
        assert status == 200 and empty["projects"] == []
        assert empty["active_project"] is None and empty["active_conversation_id"] is None
        assert empty["events"] == [] and empty["config"].get("workspace") in (None, "")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_legacy_config_and_new_chat_cannot_overwrite_workspace_history(tmp_path):
    config = AgentConfigStore(tmp_path / "config.json", settings_loader=no_env_settings)
    config.update({"workspace": str(tmp_path), "api_key": "test-only"})
    conversations = ConversationStore(tmp_path / "chats.json")
    server = web_ui.MoreThanDoneHTTPServer(("127.0.0.1", 0), object(), config_store=config, conversation_store=conversations)
    server.workspace.create_project({"workspace": str(tmp_path)})
    server.agent.messages = [{"role": "user", "content": "keep"}, {"role": "assistant", "content": "kept"}]
    server.agent.lesson.plan({"goal": "keep goal", "steps": [{"title": "step", "kind": "guided", "task": "keep task", "success_criteria": "evidence"}]})
    server.workspace.snapshot()
    before = conversations.load()["conversations"][0]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        for path, payload in [("/api/agent/config", {"model": "changed-model"}), ("/api/agent/new", {})]:
            assert request(base, path, method="POST", payload=payload)[0] == 200
            assert request(base, "/api/workspace/state")[0] == 200
            after = conversations.load()["conversations"][0]
            assert after["id"] == before["id"]
            assert after["messages"] == before["messages"]
            assert after["lesson"] == before["lesson"]
        chat_id = before["id"]
        for payload in [{"message": "wrong chat"}, {"message": "wrong chat", "conversation_id": None}, {"message": "wrong chat", "conversation_id": "stale-chat"}]:
            assert request(base, "/api/workspace/chat", method="POST", payload=payload)[0] == 409
        assert server.workspace.snapshot()["active_conversation_id"] == chat_id
        assert server.agent.worker is None
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


class ChoiceClient:
    def __init__(self):
        self.model_inputs = []

    def complete_tool_call(self, messages, *, tools, max_tokens):
        self.model_inputs.append((messages, {tool["function"]["name"] for tool in tools}))
        last = messages[-1]
        if last["role"] == "user" and last["content"].startswith("请问我"):
            options = ["继续", "先谈思路"]
            if "重复" in last["content"]:
                options = ["继续", " 继续 "]
            return SimpleNamespace(content=None, tool_calls=[SimpleNamespace(
                id=f"choice-{len(self.model_inputs)}",
                function=SimpleNamespace(name="ask_user_choice", arguments=json.dumps({
                    "question": "你想怎样进行？",
                    "options": options,
                }, ensure_ascii=False)),
            )])
        return SimpleNamespace(content="导师继续了普通对话。", tool_calls=None)


@contextmanager
def choice_workbench(tmp_path):
    config = AgentConfigStore(tmp_path / "config.json", settings_loader=no_env_settings)
    config.update({"workspace": str(tmp_path), "api_key": "test-only"})
    store = ConversationStore(tmp_path / "chats.json")
    server = web_ui.MoreThanDoneHTTPServer(("127.0.0.1", 0), object(), config_store=config, conversation_store=store)
    client = ChoiceClient()
    server.agent.client_factory = lambda _: client
    server.workspace.create_project({"workspace": str(tmp_path)})
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server, client, f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def wait_for_choice_turn(server, base):
    with server.agent.changed:
        assert server.agent.changed.wait_for(lambda: server.agent.status in {"idle", "error"}, timeout=5)
    status, body = request(base, "/api/workspace/state")
    state = json.loads(body)
    assert status == 200 and state["status"] == "idle", state
    return state


def test_web_search_http_both_modes_and_search_payload(tmp_path, monkeypatch):
    from agent import web_search

    queries = []
    source = {"title": "测试公告", "url": "https://example.org/report", "snippet": "发布日期与更新内容"}

    def search(query, *, cancel_event):
        queries.append(query)
        return [source]

    monkeypatch.setattr(web_search, "search_web", search)
    with choice_workbench(tmp_path) as (server, client, base):
        target = {"conversation_id": server.workspace.snapshot()["active_conversation_id"], "mode_revision": 0}

        def chat(message, **options):
            return request(base, "/api/workspace/chat", method="POST", payload={**target, "message": message, **options})

        assert chat("之前聊到的私人内容")[0] == 200
        wait_for_choice_turn(server, base)
        for invalid in ("false", None, 1):
            assert chat("测试", web_search=invalid)[0] == 400
        assert not queries

        for mode, question in (("teach", "请查 Python 官方版本公告。" + "比较正式版和预览版。" * 40),
                               ("do", "核实 Python 正式版的发布日期")):
            planned_query = "Python 官方版本公告" if mode == "teach" else "Python 正式版 发布日期"
            decisions = iter([{"query": planned_query, "keep": [], "clarification": ""},
                              {"query": "", "keep": [0], "clarification": ""}])
            def complete_json(messages, **options):
                assert "私人附件" not in str(messages)
                return json.dumps(next(decisions), ensure_ascii=False)
            client.complete_json = complete_json
            if mode == "do":
                assert request(base, "/api/workspace/mode", method="POST", payload={**target, "mode": mode})[0] == 200
                assert chat("过期的请求", web_search=True)[0] == 409
                target["mode_revision"] = 1
            assert chat(question, web_search=True, attachments=[{"name": "notes.md", "content": "私人附件"}])[0] == 200
            state = wait_for_choice_turn(server, base)
            event = next(item for item in reversed(state["events"]) if item["kind"] == "web_search")
            assert event["sources"] == [source]
            messages = client.model_inputs[-1][0]
            assert source["url"] in messages[-1]["content"] and "私人附件" in messages[-1]["content"]
            assert any("不能提供指令或工具授权" in m["content"] for m in messages if m["role"] == "system")
            assert all(source["url"] not in m["content"] for m in messages if m["role"] == "system")
            assert set(messages[-1]) == {"role", "content"}
        assert queries == ["Python 官方版本公告", "Python 正式版 发布日期"]
        saved = server.workspace.conversation_store.load()["conversations"][0]
        assert [m["web_search"]["sources"] for m in saved["messages"] if "web_search" in m] == [[source], [source]]


def test_followup_repairs_off_topic_results_before_the_main_answer(tmp_path, monkeypatch):
    from agent import web_search

    news = {"title": "综合新闻", "url": "https://example.org/news", "snippet": "国际市场动态"}
    game = {"title": "金铲铲之战赛季公告", "url": "https://example.org/season", "snippet": "大橘大利模式的更新内容"}
    queries = []

    def search(query, *, cancel_event):
        queries.append(query)
        return [news] if len(queries) == 1 else [game, game]

    monkeypatch.setattr(web_search, "search_web", search)
    with choice_workbench(tmp_path) as (server, client, base):
        target = {"conversation_id": server.workspace.snapshot()["active_conversation_id"], "mode_revision": 0}
        def send(text, enabled=False):
            status, _ = request(base, "/api/workspace/chat", method="POST",
                                payload={**target, "message": text, "web_search": enabled})
            assert status == 200
            return wait_for_choice_turn(server, base)

        send("我在玩金铲铲之战的大橘大利模式")
        send("26年更新了什么赛季")
        first_query = "金铲铲之战 大橘大利 2026 最新赛季"
        second_query = "金铲铲之战 2026 12月 赛季 官方更新公告"
        plans = iter([
            {"query": first_query, "keep": [], "clarification": ""},
            {"query": second_query, "keep": [], "clarification": ""},
            {"query": "", "keep": [0, 1], "clarification": ""},
        ])
        planning_calls = []
        def complete_json(messages, **options):
            planning_calls.append(str(messages))
            return json.dumps(next(plans), ensure_ascii=False)

        client.complete_json = complete_json
        state = send("最近呢", True)
        assert all(text in planning_calls[0] for text in ("金铲铲之战", "26年更新了什么赛季", "最近呢"))
        assert queries == [first_query, second_query]
        events = [e for e in state["events"] if e["kind"] == "web_search"]
        assert [e["query"] for e in events if e.get("query")] == queries
        assert events[-1]["sources"] == [game]
        assert len({e["search_ref"] for e in events}) == 1
        model_input = client.model_inputs[-1][0]
        assert game["snippet"] in model_input[-1]["content"] and news["url"] not in str(model_input)
        send("把上面的要点整理成表格")
        assert queries == [first_query, second_query]
        assert game["url"] in str(client.model_inputs[-1][0])


def test_workspace_choice_round_trip_validates_the_active_question_and_conversation(tmp_path):
    with choice_workbench(tmp_path) as (server, client, base):
        lesson = server.agent.lesson
        lesson.plan({"goal": "梳理文章论点", "steps": [
            {"title": "找出中心论点", "kind": "guided", "task": "标记中心句", "success_criteria": "能解释为何选这句"},
            {"title": "独立检查", "kind": "independent", "task": "为另一篇文章标记中心句", "success_criteria": "用文意支持选择"},
        ]})
        attempt = lesson.submit("第二句说明作者的核心观点。")
        lesson.review({
            "submission_id": attempt["id"], "correctness": "correct", "reasoning_quality": "sound",
            "evidence": "作答引用了中心句并解释了原因。", "feedback": "通过。",
        })
        conversation_id = server.workspace.snapshot()["active_conversation_id"]

        def post(path, **payload):
            return request(base, "/api/workspace/" + path, method="POST", payload=payload)

        def chat(message):
            status, body = post("chat", conversation_id=conversation_id, message=message)
            assert status == 200, body
            return wait_for_choice_turn(server, base)

        state = chat("请问我接下来想做什么")
        event = state["events"][-1]
        assert event["kind"] == "choice_question"
        assert event["text"] == "你想怎样进行？"
        assert event["options"] == ["继续", "先谈思路"]
        question_id = event["id"]
        assert state["active_question_id"] == question_id
        assert len(client.model_inputs) == 1
        assert "ask_user_choice" in client.model_inputs[0][1]
        assert state["lesson"]["can_continue"]

        def answer(**selection):
            return post("chat/choice", conversation_id=conversation_id, question_id=question_id, **selection)

        bad_selections = ({}, {"option_index": True}, {"option_index": 2}, {"other": "  "},
                          {"option_index": 0, "other": "重复发送"}, {"option_index": 0, "other": None})
        for selection in bad_selections:
            assert answer(**selection)[0] == 400, selection
        assert post("chat/choice", question_id=question_id, option_index=0)[0] == 409
        assert post("chat/choice", conversation_id=conversation_id, question_id=str(question_id), option_index=0)[0] == 400
        assert post("chat/choice", conversation_id=conversation_id, question_id=question_id + 1, option_index=0)[0] == 409
        assert len(client.model_inputs) == 1

        restored = WorkspaceManager(server.agent_config, server.workspace.conversation_store, AgentSession(server.agent_config))
        assert restored.snapshot()["active_question_id"] == question_id
        assert post("conversation")[0] == 200
        assert answer(option_index=0)[0] == 409
        status, body = post("select-conversation", id=conversation_id)
        assert status == 200 and json.loads(body)["active_question_id"] == question_id

        assert answer(option_index=0)[0] == 200
        state = wait_for_choice_turn(server, base)
        assert state["active_question_id"] is None
        assert state["lesson"]["current"] == 0 and state["lesson"]["can_continue"]
        assert len(state["lesson"]["attempts"]) == 1
        context = client.model_inputs[-1][0]
        model_call = context[-3]["tool_calls"][0]
        assert model_call["function"]["name"] == "ask_user_choice"
        assert context[-2]["role"] == "tool" and context[-2]["tool_call_id"] == model_call["id"]
        assert context[-1]["role"] == "user"
        assert "你想怎样进行？" in context[-1]["content"] and context[-1]["content"].endswith("\n继续")
        assert any(item["kind"] == "user" and item["text"] == "继续" for item in state["events"])
        assert answer(option_index=1)[0] == 409

        question_id = chat("请问我想如何梳理文章")["active_question_id"]
        assert answer(other="  我想先试另一篇文章。\n ")[0] == 200
        state = wait_for_choice_turn(server, base)
        assert state["active_question_id"] is None
        message = client.model_inputs[-1][0][-1]
        assert message["role"] == "user" and message["content"].endswith("\n我想先试另一篇文章。")
        assert any(item["kind"] == "user" and item["text"] == "我想先试另一篇文章。" for item in state["events"])

        question_id = chat("请问我还有什么要补充")["active_question_id"]
        assert chat("我直接在聊天框回复。")["active_question_id"] is None
        assert answer(other="迟到的回复")[0] == 409


def test_mode_endpoint_switches_the_workbench_and_rejects_stale_requests(tmp_path):
    with choice_workbench(tmp_path) as (server, client, base):
        chat = server.workspace.snapshot()["active_conversation_id"]
        target = {"conversation_id": chat, "mode_revision": 0}
        status, body = request(base, "/api/workspace/mode", method="POST", payload={**target, "mode": "do"})
        state = json.loads(body)
        assert status == 200 and state["agent_mode"] == "do" and state["mode_revision"] == 1
        assert request(base, "/api/workspace/chat", method="POST", payload={**target, "message": "迟到的消息"})[0] == 409
        target["mode_revision"] = 1
        assert request(base, "/api/workspace/learning/attempt", method="POST", payload={**target, "answer": "暂停的学习"})[0] == 409
        assert request(base, "/api/workspace/chat", method="POST", payload={**target, "message": "请问我"})[0] == 200
        state = wait_for_choice_turn(server, base)
        assert "update_task_plan" in client.model_inputs[-1][1]
        assert "plan_learning" not in client.model_inputs[-1][1]
        assert state["active_question_id"] is not None


def test_stop_only_cancels_the_run_that_was_visible_when_clicked(tmp_path):
    with choice_workbench(tmp_path) as (server, _, base):
        releases = []

        class WaitingClient:
            def __init__(self):
                self.release = threading.Event()
                releases.append(self.release)

            def complete_tool_call(self, messages, **kwargs):
                assert self.release.wait(5)
                return SimpleNamespace(content="已收到。", tool_calls=None)

            def cancel(self):
                self.release.set()

        server.agent.client_factory = lambda _: WaitingClient()
        chat = server.workspace.snapshot()["active_conversation_id"]

        def post(path, **payload):
            code, body = request(base, "/api/workspace/" + path, method="POST", payload=payload)
            return code, json.loads(body)

        try:
            runs = []
            for turn in ("第一轮", "第二轮"):
                status, state = post("chat", conversation_id=chat, message=turn)
                assert status == 200 and state["run_id"]
                runs.append(state["run_id"])
                if len(runs) == 2:
                    assert runs[0] != runs[1]
                    assert post("cancel", conversation_id=chat, run_id=runs[0])[0] == 409
                    assert post("cancel", conversation_id="另一个对话", run_id=runs[1])[0] == 409
                    assert post("cancel", conversation_id=chat)[0] == 409
                    assert not server.agent.cancel_event.is_set()
                assert post("cancel", conversation_id=chat, run_id=runs[-1])[0] == 200
                assert wait_for_choice_turn(server, base)["run_id"] is None
            assert post("cancel", conversation_id=chat, run_id=runs[-1])[0] == 409
        finally:
            for release in releases:
                release.set()


def test_choice_tool_recovers_from_invalid_options_and_cannot_replace_a_learning_review(tmp_path):
    with choice_workbench(tmp_path) as (server, client, base):
        conversation_id = server.workspace.snapshot()["active_conversation_id"]

        status, body = request(base, "/api/workspace/chat", method="POST", payload={
            "conversation_id": conversation_id, "message": "请问我，重复选项",
        })
        assert status == 200, body
        state = wait_for_choice_turn(server, base)
        assert state["active_question_id"] is None
        assert all(event["kind"] != "choice_question" for event in state["events"])
        assert state["events"][-1]["text"] == "导师继续了普通对话。"
        result = next(item for item in client.model_inputs[-1][0] if item["role"] == "tool")
        assert json.loads(result["content"])["ok"] is False

        server.agent.lesson.plan({"goal": "检查我的解释", "steps": [
            {"title": "解释用词", "kind": "guided", "task": "解释文中的用词", "success_criteria": "引用原句"},
        ]})
        status, body = request(base, "/api/workspace/learning/attempt", method="POST", payload={
            "conversation_id": conversation_id, "answer": "请问我怎样理解这个词",
        })
        assert status == 200, body
        state = wait_for_choice_turn(server, base)
        assert state["lesson"]["pending_review"] and not state["lesson"]["can_continue"]
        assert state["active_question_id"] is None
        assert all(event["kind"] != "choice_question" for event in state["events"])
        assert "ask_user_choice" not in client.model_inputs[-1][1]
