"""Exercise production attachment selection, draft isolation and submission."""

import pytest

from test_learning_ui import functions, run_js
from test_workspace import make_manager, wait_idle


@pytest.mark.parametrize("action", ["move", "workspace"])
def test_in_flight_files_cannot_be_read_from_a_changed_workspace(tmp_path, action):
    manager, _, _, first = make_manager(tmp_path)
    state = manager.snapshot()
    chat = state["active_conversation_id"]
    second = tmp_path / "other"
    second.mkdir()
    for folder in (first, second):
        (folder / "README.md").write_text(folder.name, encoding="utf-8")
    path, = manager.attachment_paths("README", conversation_id=chat)
    target = dict(conversation_id=chat, mode_revision=state["mode_revision"],
                  expected_workspace=state["active_project"]["workspace"])
    if action == "move":
        target_id = manager.create_project({"workspace": str(second)})["active_project_id"]
        manager.select_conversation(chat)
        manager.edit_conversation(chat, "move", target_id)
    else:
        manager.edit_project(state["active_project_id"], "workspace", str(second))
    with pytest.raises(RuntimeError, match="工作区已变更"):
        manager.send("read", attachments=[{"path": path}], **target)
    with pytest.raises(RuntimeError, match="工作区已变更"):
        manager.submit_attempt("my attempt", paths=[path], **target)
    assert not manager.session.messages
    target["expected_workspace"] = manager.snapshot()["active_project"]["workspace"]
    manager.send("read", attachments=[{"path": path}], **target)
    wait_idle(manager.session)
    user = next(message for message in manager.session.messages if message["role"] == "user")
    assert user["attachments"] == [{"name": path, "content": second.name}]


def test_mention_preserves_text_after_cursor_and_ignores_email():
    run_js(r'''
const assert = require("node:assert/strict");
const ui = {data: {active_conversation_id: 'chat'}};
let option;
const els = {message: {focus() {}, setRangeText(_, start, end) {
  this.value = this.value.slice(0, start) + this.value.slice(end);
}}, addAttachment: {}, attachmentStatus: {}, attachmentPicker: {},
attachmentResults: {replaceChildren() {}, append(node) {option = node;}}};
const studyText = () => ({setAttribute() {}, append() {}, addEventListener(_, fn) {this.click = fn;}});
const api = async () => ({paths: ["README.md"]});
const resizeComposer = () => {};
function addAttachments(files) { assert.deepEqual(files, [{path: 'README.md'}]); return true; }
''' + functions("closeAttachmentPicker", "updateAttachmentPicker") + r'''
(async () => {
  for (const name of ['@README', '＠README']) {
    const left = "请看" + name;
    Object.assign(els.message, {value: left + '，帮我总结。', selectionStart: left.length, selectionEnd: left.length});
    updateAttachmentPicker();
    await new Promise(resolve => setTimeout(resolve, 200));
    option.click();
    assert.equal(els.message.value, "请看，帮我总结。");
  }
  Object.assign(els.message, {value: 'a@b.cn', selectionStart: 6, selectionEnd: 6});
  updateAttachmentPicker();
  assert.equal(ui.mention, null);
})();
''')


def test_moving_inactive_conversation_invalidates_only_its_files():
    run_js(r'''
const assert = require("node:assert/strict");
const els = {message:{value:'keep me'}, evidencePaths:{value:'README.md'}};
const ui = {attachmentWorkspaces: new Map(), attachmentDrafts: new Map(), evidenceConversationId:'B',
  evidenceDrafts: new Map([['A|step', {paths:'README.md', prediction:'prediction'}]])};
const errors = [];
function toast(error) { errors.push(error); }
''' + functions("composerDraftKey", "syncAttachmentWorkspace") + r'''
const first = {active_conversation_id: 'A', active_project: {workspace: 'first'}};
const other = {active_conversation_id: 'B', active_project: {workspace: 'second'}};
syncAttachmentWorkspace(first);
for (const key of ['A|teach','A|do','B|teach']) ui.attachmentDrafts.set(key, [{path:'README.md'}]);
syncAttachmentWorkspace(other);
assert.equal(syncAttachmentWorkspace({...first, active_project: other.active_project}), true);
assert.deepEqual([...ui.attachmentDrafts.keys()], ['B|teach']);
assert.deepEqual(ui.evidenceDrafts.get('A|step'), {paths:'', prediction:'prediction'});
assert.equal(els.evidencePaths.value, 'README.md');
assert.equal(els.message.value, 'keep me');
assert.match(errors.pop(), /工作区/);
assert.equal(syncAttachmentWorkspace({...other, active_project: first.active_project}), true);
assert.equal(els.evidencePaths.value, '');
''')


def test_attempt_keeps_files_on_cancel_failure_or_unsupported_selection():
    run_js(r'''
const assert = require("node:assert/strict");
const els = new Proxy({message:{value:'my explanation'}}, {get:(t,k)=>t[k] ||= {value:''}});
const ui = {data:{active_conversation_id:'A',active_project:{workspace:'source'}}, attachmentDrafts:new Map()};
const window = {confirm: () => false};
const errors = [], requests = [];
function toast(error) {errors.push(error);}
async function submitComposer(path, body) {requests.push(body); return false;}
''' + functions("composerDraftKey", "selectedEvidencePaths", "attemptEvidencePayload", "evidenceFormValues",
                "submitAttempt", "sendMessage", "clearSentAttachments") + r'''
(async () => {
  const files = [{path:'README.md'}];
  ui.attachmentDrafts.set('A|teach', files);
  await submitAttempt();
  assert.equal(requests.length, 0);
  window.confirm = () => true;
  await submitAttempt();
  assert.deepEqual(requests.pop(), {answer:'my explanation', paths:['README.md'], expected_workspace:'source'});
  assert.equal(ui.attachmentDrafts.get('A|teach'), files);
  els.evidencePaths.value = 'one\ntwo\nthree';
  await submitAttempt();
  assert.match(errors.pop(), /最多/);
  els.evidencePaths.value = '';
  files.push({name:'private.md',content:'private'});
  await submitAttempt();
  assert.match(errors.pop(), /工作区/);
  assert.equal(requests.length, 0);
  assert.equal(ui.attachmentDrafts.get('A|teach'), files);
  await sendMessage({preventDefault() {}});
  assert.deepEqual(requests.pop(), {message:'my explanation', attachments:files, expected_workspace:'source'});
})();
''')
