"""Exercise model-initiated web lookups inside the normal tool loop."""

import json
from types import SimpleNamespace

import pytest

from agent.agent_config import AgentConfig
from agent.local_agent import LocalAgent
from agent.tools import ToolRuntime


def call(name, arguments, call_id):
    return {"id": call_id, "type": "function", "function": {
        "name": name, "arguments": json.dumps(arguments, ensure_ascii=False),
    }}


class ScriptedClient:
    def __init__(self, batches):
        self.batches = iter(batches)
        self.requests = []

    def complete_tool_call(self, messages, *, tools, max_tokens):
        self.requests.append((messages, {tool["function"]["name"] for tool in tools}))
        calls = next(self.batches)
        return SimpleNamespace(tool_calls=calls, content="" if calls else "核对完成")


def test_model_can_look_up_a_missing_fact_after_using_another_tool(tmp_path):
    lookup = call("web_search", {"focus": "上次公告和新赛季的生效日期"}, "lookup")
    client = ScriptedClient([[call("list_dir", {}, "list")], [lookup, {**lookup, "id": "duplicate"}], []])
    user_message = {"role": "user", "content": "整理已知资料，再核实赛季的生效日期"}
    history = [user_message]
    config = AgentConfig(workspace=tmp_path)
    lookups = []

    def search_more(focus):
        lookups.append(focus)
        result = {"status": "ok", "sources": [{"title": "官方公告", "url": "https://example.org/season",
                                                "snippet": "示例赛季生效日"}], "remaining": 0}
        user_message["web_search"] = result
        return result

    LocalAgent(config, client, ToolRuntime(config), emit=lambda *_: None,
               messages=history, agent_mode="do", search_more=search_more).run()
    assert lookups == ["上次公告和新赛季的生效日期"]
    assert "web_search" in client.requests[1][1]
    final_messages, final_tools = client.requests[-1]
    assert "web_search" not in final_tools
    assert any("示例赛季生效日" in m.get("content", "") for m in final_messages)
    results = {m["tool_call_id"]: json.loads(m["content"]) for m in history if m["role"] == "tool"}
    assert results["lookup"]["source_count"] == 1
    assert results["duplicate"]["ok"] is False


@pytest.mark.parametrize("protected", [False, True])
def test_invented_search_call_cannot_run_without_permission_or_during_assessment(tmp_path, protected):
    config = AgentConfig(workspace=tmp_path)
    runtime = ToolRuntime(config)
    if protected:
        runtime.notebook.plan({"goal": "独立查证", "steps": [
            {"title": "判断", "kind": "independent", "task": "给出理由", "success_criteria": "合理说明"},
        ]})
    client = ScriptedClient([[call("web_search", {"focus": "本题答案"}, "unauthorized")], []])
    history = [{"role": "user", "content": "给一个提示"}]
    LocalAgent(config, client, runtime, emit=lambda *_: None, messages=history,
               search_more=(lambda _: pytest.fail("unexpected search")) if protected else None).run()
    assert "web_search" not in client.requests[0][1]
    result = next(m for m in history if m["role"] == "tool")
    assert json.loads(result["content"])["ok"] is False
