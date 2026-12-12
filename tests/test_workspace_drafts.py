"""Drafts stay local and never select a file on the user's behalf."""

import json

import pytest

from agent.conversations import ConversationStore
from agent.local_agent import AgentSession
from agent.workspace import WorkspaceManager
from test_learning_ui import functions, run_js
from test_workspace import make_manager


def test_drafts_survive_restart_without_entering_history(tmp_path):
    manager, store, config, _ = make_manager(tmp_path)
    first = manager.snapshot()
    chat = first["active_conversation_id"]
    teaching = {"text": "  中文\n草稿 ", "step_id": "a", "prediction": "42", "confidence": "0",
                "observed_result": "43", "reselect_files": True}
    manager.save_draft({"conversation_id": chat, "mode": "teach", "draft": {
        **teaching, "attachments": [{"name": "private.txt", "content": "private"}],
        "paths": ["private.txt"], "api_key": "private"}})
    manager.save_draft({"conversation_id": chat, "mode": "do", "draft": {"text": "task"}})
    assert "private" not in store.path.read_text(encoding="utf-8")
    restored = WorkspaceManager(config, ConversationStore(store.path), AgentSession(config))
    state = restored.snapshot()
    assert state["draft"] == teaching
    assert state["active_conversation"] == first["active_conversation"]
    assert not state["events"] and not restored.session.messages
    state = restored.set_mode("do", conversation_id=chat, mode_revision=0)
    assert state["draft"] == {"text": "task"}
    restored.save_draft({"conversation_id": chat, "mode": "do", "draft": {"text": ""}})
    assert restored.snapshot()["draft"] == {}
    assert restored.set_mode("teach", conversation_id=chat, mode_revision=1)["draft"] == teaching


def test_delayed_saves_do_not_switch_or_recreate_conversations(tmp_path):
    manager, store, _, _ = make_manager(tmp_path)
    first = manager.snapshot()
    old = first["active_conversation_id"]
    other = manager.new_conversation(first["active_project_id"])["active_conversation_id"]
    payload = {"conversation_id": old, "mode": "teach", "draft": {"text": "old draft"}}
    manager.save_draft(payload)
    assert manager.snapshot()["active_conversation_id"] == other and manager.snapshot()["draft"] == {}
    assert manager.select_conversation(old)["draft"] == payload["draft"]
    manager.delete_conversation(old)
    manager.save_draft(payload)
    assert "old draft" not in json.dumps(store.load())
    assert manager.snapshot()["active_conversation_id"] == other


@pytest.mark.parametrize("value", [True, "x" * 20001, "\ud800"])
def test_bad_draft_leaves_previous_save_intact(tmp_path, value):
    manager, _, _, _ = make_manager(tmp_path)
    payload = {"conversation_id": manager.snapshot()["active_conversation_id"], "mode": "teach"}
    manager.save_draft({**payload, "draft": {"text": "ok"}})
    with pytest.raises(ValueError):
        manager.save_draft({**payload, "draft": {"text": value}})
    assert manager.snapshot()["draft"] == {"text": "ok"}


def test_autosave_orders_writes_and_never_sends_attachment_data():
    run_js(r'''
const assert = require("node:assert/strict");
const ui = {data:{active_conversation_id:"A", agent_mode:"teach"}, draftWrite:Promise.resolve(),
  filesToReselect:new Set(), attachmentDrafts:new Map([["A|teach", [{name:"private", content:"secret"}]]])};
const els = new Proxy({}, {get:(obj,k)=>obj[k] ||= {value:""}});
const writes = [];
async function api(path, options) {
  writes.push([path,JSON.parse(options.body)]);
  await new Promise(resolve=>setTimeout(resolve,10));
}
''' + functions("composerDraftKey", "queueDraft", "flushDraft") + r'''
(async () => {
  els.message.value = "draft";
  queueDraft();
  els.message.value = "draft v2";
  els.evidencePaths.value = "private.txt";
  flushDraft();
  els.message.value = els.evidencePaths.value = "";
  ui.attachmentDrafts.clear();
  queueDraft(true);
  await ui.draftWrite;
  assert.equal(writes.length,2);
  assert.equal(writes[0][0],"/api/workspace/draft");
  assert.equal(writes[0][1].draft.text,"draft v2");
  assert.equal(writes[0][1].draft.reselect_files,true);
  assert(!/private|secret/.test(JSON.stringify(writes)));
  assert.equal(writes[1][1].draft.text,"");
  assert.equal(writes[1][1].draft.reselect_files,false);
  assert.equal(els.draftStatus.textContent,"");
})().catch(e=>{console.error(e);process.exitCode=1;});
''')
