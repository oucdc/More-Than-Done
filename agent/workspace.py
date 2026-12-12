"""Codex-style projects, conversations and active workspace state."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from pathlib import Path
import threading
from uuid import uuid4
from typing import Any

from agent.agent_config import AgentConfigStore
from agent.command_environment import describe_environment
from agent.conversations import ConversationStore, ConversationStoreError
from agent.local_agent import AgentSession
from agent.artifacts import (
    capture_artifacts, capture_chat_attachments, create_practice, discard_practice,
    practice_state, search_attachment_paths,
)
from config import PROJECT_ROOT
from learning.portfolio import build_portfolio


MODEL_OPTIONS = [
    {"id": "deepseek-flash", "label": "DeepSeek Flash", "note": "默认，支持工具调用"},
    {"id": "deepseek-chat", "label": "DeepSeek Chat", "note": "通用对话模型"},
    {
        "id": "deepseek-reasoner",
        "label": "DeepSeek Reasoner",
        "note": "推理模型",
    },
]

REASONING_LEVELS = [
    {"id": "low", "label": "低", "note": "快速、简洁"},
    {"id": "medium", "label": "中", "note": "平衡（默认）"},
    {"id": "high", "label": "高", "note": "更深入，输出预算更大"},
]


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


class WorkspaceManager:
    """Persist Codex-like projects and switch the one active Agent conversation."""

    def __init__(
        self,
        config_store: AgentConfigStore,
        conversation_store: ConversationStore,
        session: AgentSession,
    ) -> None:
        self.config_store = config_store
        self.conversation_store = conversation_store
        self.session = session
        self.lock = threading.RLock()
        self._loaded_conversation_id: str | None = None
        self.revision = 0
        self.state_epoch = uuid4().hex
        self.session.on_update = self._persist_session
        self.session.choice_questions = True

    def _persist_session(self) -> None:
        with self.lock:
            document = self.conversation_store.load()
            self._persist_locked(document)

    def _active_project_locked(self, document: dict[str, Any]) -> dict[str, Any] | None:
        active_id = document.get("active_project_id")
        return next(
            (project for project in document["projects"] if project["id"] == active_id),
            None,
        )

    def _active_conversation_locked(self, document: dict[str, Any]) -> dict[str, Any] | None:
        active_id = document.get("active_conversation_id")
        return next(
            (conversation for conversation in document["conversations"] if conversation["id"] == active_id),
            None,
        )

    def _assert_idle_locked(self) -> None:
        if self.session.worker is not None and self.session.worker.is_alive():
            raise RuntimeError("当前 Agent 仍在运行，请先取消或等待完成。")

    def _sync_workspace_locked(self, workspace: str) -> None:
        # The project document is the only persisted owner of its execution root.
        self.session.bind_workspace(workspace)

    def _load_active_locked(self, conversation: dict[str, Any]) -> None:
        if self._loaded_conversation_id == conversation["id"]:
            return
        self.session.load_conversation(
            conversation.get("messages", []),
            conversation.get("events", []),
            conversation.get("lesson"),
            agent_mode=conversation.get("agent_mode", "teach"),
            mode_revision=conversation.get("mode_revision", 0),
            task=conversation.get("task"),
            context_checkpoints=conversation.get("context_checkpoints"),
        )
        self._loaded_conversation_id = conversation["id"]

    def _clear_active_locked(self) -> None:
        if self._loaded_conversation_id is not None or self.session.events or self.session.messages or self.session.lesson.public()["steps"]:
            self.session.load_conversation([], [], None)
        self._loaded_conversation_id = None

    def _require_project_locked(self) -> dict[str, Any]:
        document = self._ensure_locked()
        if self._active_project_locked(document) is None:
            raise ValueError("请先创建或选择项目。")
        return document

    def _ensure_locked(self) -> dict[str, Any]:
        document = self.conversation_store.load()
        changed = False

        project = self._active_project_locked(document)
        if project is None:
            # No visible project is a valid durable state; never recreate one
            # from the last command workspace merely to fill the sidebar.
            document["active_project_id"] = None
            document["active_conversation_id"] = None
            self._clear_active_locked()
            self._sync_workspace_locked(str(PROJECT_ROOT))
            return document

        project_conversations = [
            conversation
            for conversation in document["conversations"]
            if conversation["project_id"] == project["id"] and not conversation.get("archived", False)
        ]
        conversation = self._active_conversation_locked(document)
        if conversation and self._loaded_conversation_id not in (None, conversation["id"]):
            self._assert_idle_locked()
            self._persist_locked(document)
        if conversation is None or conversation["project_id"] != project["id"] or conversation.get("archived", False):
            if project_conversations:
                conversation = max(project_conversations, key=lambda item: item["updated_at"])
            else:
                conversation = ConversationStore.make_conversation(project["id"])
                document["conversations"].append(conversation)
            document["active_conversation_id"] = conversation["id"]
            changed = True

        if changed:
            self.conversation_store.save(document)
        self._sync_workspace_locked(project["workspace"])
        self._load_active_locked(conversation)
        return document

    def _persist_locked(self, document: dict[str, Any]) -> None:
        conversation = next((item for item in document["conversations"]
                             if item["id"] == self._loaded_conversation_id), None)
        project = next((item for item in document["projects"]
                        if conversation and item["id"] == conversation["project_id"]), None)
        if conversation is None or project is None:
            return
        with self.session.lock:
            messages, events = self.session.export_conversation()
            fields = {"messages": messages, "events": events, "lesson": self.session.lesson.export(),
                      "agent_mode": self.session.agent_mode, "mode_revision": self.session.mode_revision,
                      "task": self.session.task.export(), "context_checkpoints": deepcopy(self.session.context_checkpoints)}
        if all(conversation.get(key) == value for key, value in fields.items()):
            return
        conversation.update(fields)
        if not conversation.get("title_custom", False) and conversation.get("title") in (None, "", "新对话"):
            for message in messages:
                if message.get("role") == "user" and isinstance(message.get("content"), str):
                    title = message["content"].strip().replace("\n", " ")
                    if title:
                        conversation["title"] = title[:48]
                    break
        conversation["updated_at"] = _now()
        self.conversation_store.save(document)

    def _state_locked(self) -> dict[str, Any]:
        document = self._ensure_locked()
        if self.session.worker is None or not self.session.worker.is_alive():
            self._persist_locked(document)
        state = self.session.snapshot()
        project = self._active_project_locked(document)
        conversation = self._active_conversation_locked(document)
        if project is None:
            state["config"] = {**state.get("config", {}), "workspace": ""}
        projects = []
        for item in document["projects"]:
            projects.append({
                **item,
                "total_conversation_count": sum(1 for chat in document["conversations"] if chat["project_id"] == item["id"]),
                "conversation_count": sum(
                    1 for chat in document["conversations"] if chat["project_id"] == item["id"] and not chat.get("archived", False)
                ),
            })
        conversations = sorted(
            document["conversations"],
            key=lambda item: item["updated_at"],
            reverse=True,
        )
        summaries = [
            {
                "id": item["id"],
                "project_id": item["project_id"],
                "title": item["title"],
                "updated_at": item["updated_at"],
                "message_count": len(item.get("messages", [])),
                "pinned": item.get("pinned", False),
                "archived": item.get("archived", False),
                "agent_mode": item.get("agent_mode", "teach"),
            }
            for item in conversations
        ]
        active_summary = next(
            (
                item for item in summaries
                if conversation is not None and item["id"] == conversation["id"]
            ),
            None,
        )
        return {
            **state,
            "projects": [item for item in projects if not item.get("archived", False)],
            "archived_projects": [item for item in projects if item.get("archived", False)],
            "conversations": [item for item in summaries if not item["archived"] and item["project_id"] in {p["id"] for p in projects if not p.get("archived", False)}],
            "archived_conversations": [item for item in summaries if item["archived"] and item["project_id"] in {p["id"] for p in projects if not p.get("archived", False)}],
            "active_project_id": project["id"] if project else None,
            "active_conversation_id": conversation["id"] if conversation else None,
            "active_project": project,
            "active_conversation": active_summary,
            "draft": conversation.get("drafts", {}).get(self.session.agent_mode, {}) if conversation else {},
            "environment": describe_environment(Path(project["workspace"])) if project and Path(project["workspace"]).is_dir() else {},
            "workspace_error": "工作区文件夹不存在，请在项目菜单中重新选择文件夹。" if project and not Path(project["workspace"]).is_dir() else None,
            "models": MODEL_OPTIONS,
            "reasoning_levels": REASONING_LEVELS,
            "workspace_version": self.revision,
            "state_epoch": self.state_epoch,
        }

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            return self._state_locked()

    def save_draft(self, payload: dict) -> dict:
        """Save text only, independently of the active tab, mode and model history."""
        mode, raw = payload.get("mode"), payload.get("draft")
        if mode not in ("teach", "do") or not isinstance(raw, dict):
            raise ValueError("草稿格式无效。")
        draft = {}
        limits = {"text": 20_000}
        if mode == "teach":
            limits.update(step_id=128, prediction=2000, confidence=12, observed_result=2000)
        for key, limit in limits.items():
            value = raw.get(key, "")
            if not isinstance(value, str) or len(value) > limit or any(0xD800 <= ord(c) <= 0xDFFF for c in value):
                raise ValueError("草稿内容超长或格式无效。")
            if value:
                draft[key] = value
        if not any(k in draft for k in ("prediction", "confidence", "observed_result")):
            draft.pop("step_id", None)
        if raw.get("reselect_files") is True:
            draft["reselect_files"] = True
        with self.lock:
            document = self.conversation_store.load()
            # Delayed saves cannot recreate a deleted conversation or switch the active one.
            item = next((c for c in document["conversations"] if c["id"] == payload.get("conversation_id")), None)
            if item is not None:
                drafts = item.setdefault("drafts", {})
                if drafts.get(mode, {}) != draft:
                    if draft:
                        drafts[mode] = draft
                    else:
                        drafts.pop(mode, None)
                    self.conversation_store.save(document)
        return {"ok": True}

    def create_project(self, payload: object) -> dict[str, Any]:
        with self.lock:
            self._ensure_locked()
            self._assert_idle_locked()
            if not isinstance(payload, dict):
                raise ValueError("项目参数必须是 JSON 对象。")
            project = ConversationStore.make_project(payload.get("name"), payload.get("workspace"))
            conversation = ConversationStore.make_conversation(project["id"])
            document = self.conversation_store.load()
            self._persist_locked(document)
            document["projects"].append(project)
            document["conversations"].append(conversation)
            document["active_project_id"] = project["id"]
            document["active_conversation_id"] = conversation["id"]
            self.conversation_store.save(document)
            self._loaded_conversation_id = None
            self._sync_workspace_locked(project["workspace"])
            self._load_active_locked(conversation)
            return self._state_locked()

    def select_project(self, project_id: object) -> dict[str, Any]:
        with self.lock:
            document = self._ensure_locked()
            self._assert_idle_locked()
            if not isinstance(project_id, str):
                raise ValueError("项目 ID 无效。")
            project = next(
                (item for item in document["projects"] if item["id"] == project_id),
                None,
            )
            if project is None or project.get("archived", False):
                raise ValueError("项目不存在或已归档。")
            conversations = [
                item for item in document["conversations"]
                if item["project_id"] == project["id"] and not item.get("archived", False)
            ]
            self._persist_locked(document)
            if conversations:
                conversation = max(conversations, key=lambda item: item["updated_at"])
            else:
                conversation = ConversationStore.make_conversation(project["id"])
                document["conversations"].append(conversation)
            document["active_project_id"] = project["id"]
            document["active_conversation_id"] = conversation["id"]
            self.conversation_store.save(document)
            self._loaded_conversation_id = None
            self._sync_workspace_locked(project["workspace"])
            self._load_active_locked(conversation)
            return self._state_locked()

    def new_conversation(self, project_id: object = None) -> dict[str, Any]:
        with self.lock:
            document = self._require_project_locked()
            self._assert_idle_locked()
            active_project = self._active_project_locked(document)
            target_project_id = project_id if isinstance(project_id, str) else (
                active_project["id"] if active_project else None
            )
            if target_project_id is None:
                raise ValueError("没有可用项目。")
            project = next(
                (item for item in document["projects"] if item["id"] == target_project_id),
                None,
            )
            if project is None or project.get("archived", False):
                raise ValueError("项目不存在或已归档。")
            conversation = ConversationStore.make_conversation(project["id"])
            self._persist_locked(document)
            document["conversations"].append(conversation)
            document["active_project_id"] = project["id"]
            document["active_conversation_id"] = conversation["id"]
            self.conversation_store.save(document)
            self._loaded_conversation_id = None
            self._sync_workspace_locked(project["workspace"])
            self._load_active_locked(conversation)
            return self._state_locked()

    def select_conversation(self, conversation_id: object) -> dict[str, Any]:
        with self.lock:
            document = self._ensure_locked()
            self._assert_idle_locked()
            if not isinstance(conversation_id, str):
                raise ValueError("对话 ID 无效。")
            conversation = next(
                (item for item in document["conversations"] if item["id"] == conversation_id),
                None,
            )
            if conversation is None:
                raise ValueError("对话不存在。")
            if conversation.get("archived", False):
                raise ValueError("请先恢复已归档的对话。")
            project = next(
                (item for item in document["projects"] if item["id"] == conversation["project_id"]),
                None,
            )
            if project is None or project.get("archived", False):
                raise ValueError("对话所属项目不存在或已归档。")
            self._persist_locked(document)
            document["active_project_id"] = project["id"]
            document["active_conversation_id"] = conversation["id"]
            self.conversation_store.save(document)
            self._loaded_conversation_id = None
            self._sync_workspace_locked(project["workspace"])
            self._load_active_locked(conversation)
            return self._state_locked()

    def edit_project(self, project_id: object, action: str, value: object = None) -> dict[str, Any]:
        """Update project metadata or remove the project and its conversations."""
        with self.lock:
            document = self._ensure_locked()
            self._assert_idle_locked()
            if not isinstance(project_id, str) or not project_id:
                raise ValueError("项目 ID 无效。")
            target = next((item for item in document["projects"] if item["id"] == project_id), None)
            if target is None:
                raise ValueError("项目不存在或已被删除。")
            if action == "rename":
                if not isinstance(value, str) or not value.strip() or len(value.strip()) > 120:
                    raise ValueError("项目名称须为 1 到 120 个字符。")
            elif action in {"pin", "archive"}:
                if type(value) is not bool:
                    raise ValueError("操作参数无效。")
                if action == "pin" and target.get("archived", False):
                    raise ValueError("请先恢复已归档的项目。")
            elif action == "workspace":
                value = ConversationStore.make_project(target["name"], value)["workspace"]
            elif action != "delete":
                raise ValueError("不支持此项目操作。")

            self._persist_locked(document)
            active = document["active_project_id"] == project_id
            if action == "rename":
                target["name"] = value.strip()
            elif action == "pin":
                target["pinned"] = value
            elif action == "archive":
                target["archived"] = value
            elif action == "workspace":
                target["workspace"] = value
            else:
                document["projects"] = [item for item in document["projects"] if item["id"] != project_id]
                document["conversations"] = [item for item in document["conversations"] if item["project_id"] != project_id]

            replacement = None
            removing_active = active and (action == "delete" or (action == "archive" and value))
            restoring_empty = action == "archive" and value is False and document["active_project_id"] is None
            if removing_active or restoring_empty:
                project = target if restoring_empty else next((item for item in document["projects"] if not item.get("archived", False)), None)
                if project is None:
                    document["active_project_id"] = None
                    document["active_conversation_id"] = None
                else:
                    choices = [item for item in document["conversations"] if item["project_id"] == project["id"] and not item.get("archived", False)]
                    replacement = max(choices, key=lambda item: item["updated_at"]) if choices else ConversationStore.make_conversation(project["id"])
                    if not choices:
                        document["conversations"].append(replacement)
                    document["active_project_id"] = project["id"]
                    document["active_conversation_id"] = replacement["id"]
            # Commit before changing the live execution root or conversation.
            self.conversation_store.save(document)
            if removing_active or restoring_empty:
                self._sync_workspace_locked(project["workspace"] if project else str(PROJECT_ROOT))
            if replacement is not None:
                self._loaded_conversation_id = None
                self._load_active_locked(replacement)
            if removing_active and replacement is None:
                self._clear_active_locked()
            if action == "workspace" and active:
                self._sync_workspace_locked(value)
                self.session.invalidate_system_prompt()
            self.revision += 1
            self.session.notify_state_change()
            return self._state_locked()

    def delete_conversation(self, conversation_id: object) -> dict[str, Any]:
        """Delete a single chat, retaining a valid active chat in its project."""
        with self.lock:
            document = self._ensure_locked()
            self._assert_idle_locked()
            if not isinstance(conversation_id, str) or not conversation_id:
                raise ValueError("对话 ID 无效。")
            target = next((item for item in document["conversations"] if item["id"] == conversation_id), None)
            if target is None:
                raise ValueError("对话不存在或已被删除。")
            self._persist_locked(document)
            was_active = document["active_conversation_id"] == conversation_id
            document["conversations"] = [item for item in document["conversations"] if item["id"] != conversation_id]
            replacement = None
            if was_active:
                remaining = [item for item in document["conversations"] if item["project_id"] == target["project_id"] and not item.get("archived", False)]
                if remaining:
                    replacement = max(remaining, key=lambda item: item["updated_at"])
                else:
                    replacement = ConversationStore.make_conversation(target["project_id"])
                    document["conversations"].append(replacement)
                document["active_conversation_id"] = replacement["id"]
            # Save before replacing the in-memory chat, so a failed write keeps it intact.
            self.conversation_store.save(document)
            if replacement is not None:
                self._loaded_conversation_id = None
                self._load_active_locked(replacement)
            self.revision += 1
            self.session.notify_state_change()
            return self._state_locked()

    def edit_conversation(self, conversation_id: object, action: str, value: object = None) -> dict[str, Any]:
        """Rename, pin, archive, restore, or move one persisted conversation."""
        with self.lock:
            document = self._ensure_locked()
            self._assert_idle_locked()
            if not isinstance(conversation_id, str) or not conversation_id:
                raise ValueError("对话 ID 无效。")
            target = next((item for item in document["conversations"] if item["id"] == conversation_id), None)
            if target is None:
                raise ValueError("对话不存在或已被删除。")
            if action == "rename":
                if not isinstance(value, str) or not value.strip() or len(value.strip()) > 80:
                    raise ValueError("对话名称须为 1 到 80 个字符。")
            elif action in {"pin", "archive"}:
                if type(value) is not bool:
                    raise ValueError("操作参数无效。")
                if action == "pin" and target.get("archived", False):
                    raise ValueError("请先恢复已归档的对话。")
            elif action == "move":
                if target.get("archived", False):
                    raise ValueError("请先恢复已归档的对话。")
                project = next((item for item in document["projects"] if item["id"] == value), None)
                if project is None or project.get("archived", False):
                    raise ValueError("目标项目不存在或已归档。")
                if not Path(project["workspace"]).is_dir():
                    raise ValueError("目标项目的工作区不存在。")
            else:
                raise ValueError("不支持此对话操作。")

            self._persist_locked(document)
            active = document["active_conversation_id"] == conversation_id
            replacement = None
            if action == "rename":
                target["title"] = value.strip()
                target["title_custom"] = True
            elif action == "pin":
                target["pinned"] = value
            elif action == "archive":
                target["archived"] = value
                if value and active:
                    choices = [item for item in document["conversations"] if item["project_id"] == target["project_id"] and not item.get("archived", False)]
                    replacement = max(choices, key=lambda item: item["updated_at"]) if choices else ConversationStore.make_conversation(target["project_id"])
                    if not choices:
                        document["conversations"].append(replacement)
                    document["active_conversation_id"] = replacement["id"]
            elif action == "move":
                if active:
                    document["active_project_id"] = project["id"]
                target["project_id"] = project["id"]

            self.conversation_store.save(document)
            if action == "move" and active:
                self._sync_workspace_locked(project["workspace"])
            if replacement is not None:
                self._loaded_conversation_id = None
                self._load_active_locked(replacement)
            elif action == "move" and active:
                self.session.invalidate_system_prompt()
            self.revision += 1
            self.session.notify_state_change()
            return self._state_locked()

    def save_config(self, payload: object) -> dict[str, Any]:
        with self.lock, self.session.lock:
            self._ensure_locked()
            self._assert_idle_locked()
            if not isinstance(payload, dict):
                raise ValueError("配置内容必须是 JSON 对象。")
            values = dict(payload)
            # The project owns its path; settings must remain usable offline.
            values.pop("workspace", None)
            self.config_store.update(values)
            self.session.invalidate_system_prompt()
            self.revision += 1
            self.session.notify_state_change()
            return self._state_locked()

    def _check_target_locked(self, conversation_id: object, mode_revision: object = None) -> None:
        if conversation_id is not None and conversation_id != self._loaded_conversation_id:
            raise RuntimeError("对话已切换，请确认当前对话后重新发送。")
        if mode_revision is not None and (type(mode_revision) is not int or mode_revision != self.session.mode_revision):
            raise RuntimeError("对话模式已切换，请确认当前模式后重试。")

    def set_mode(self, mode, *, conversation_id, mode_revision) -> dict[str, Any]:
        with self.lock, self.session.lock:
            document = self._require_project_locked()
            self._assert_idle_locked()
            if mode not in ("teach", "do") or not isinstance(conversation_id, str) or type(mode_revision) is not int:
                raise ValueError("对话模式、目标或版本无效。")
            self._check_target_locked(conversation_id, mode_revision)
            if mode == self.session.agent_mode:
                return self._state_locked()
            self._persist_locked(document)
            conversation = self._active_conversation_locked(document)
            revision = self.session.mode_revision + 1
            label = "帮我完成" if mode == "do" else "带我学会"
            notice = f"已切换至“{label}”。"
            event = {"id": self.session.next_event_id, "kind": "system",
                     "text": notice, "time": datetime.now().astimezone().strftime("%H:%M")}
            events = [*conversation["events"], event]
            conversation.update(agent_mode=mode, mode_revision=revision, events=events, updated_at=_now())
            self.conversation_store.save(document)
            self.session.agent_mode = mode
            self.session.mode_revision = revision
            self.session.events.append(event)
            self.session.next_event_id += 1
            self.session.notify_state_change()
            self.revision += 1
            return self._state_locked()

    def attachment_paths(self, query: str, *, conversation_id: object) -> list[str]:
        with self.lock:
            self._require_project_locked()
            self._check_target_locked(conversation_id)
            config = self.session.load_config()
        return search_attachment_paths(config, query)

    def _attachment_config_locked(self, expected_workspace):
        config = self.session.load_config()
        if expected_workspace is not None and expected_workspace != str(config.workspace):
            raise RuntimeError("工作区已变更，请重新选择文件。")
        return config

    def send(self, message: object, *, conversation_id: object = None, mode_revision=None,
             attachments=None, web_search: bool = False, expected_workspace=None) -> dict[str, Any]:
        with self.lock:
            self._require_project_locked()
            self._check_target_locked(conversation_id, mode_revision)
            captured = None
            if attachments is not None:
                self._assert_idle_locked()
                captured = capture_chat_attachments(self._attachment_config_locked(expected_workspace), attachments)
            self.session.send(message, attachments=captured, web_search=web_search)
            return self._state_locked()

    def answer_choice(self, question_id: object, *, conversation_id: object,
                      option_index: object = None, other: object = None, mode_revision=None) -> dict[str, Any]:
        with self.lock:
            self._require_project_locked()
            self._check_target_locked(conversation_id or "", mode_revision)
            self.session.answer_choice(question_id, option_index=option_index, other=other)
            return self._state_locked()

    def approve(self, approval_id: object, allow: object) -> dict[str, Any]:
        with self.lock:
            self._ensure_locked()
            self.session.approve(approval_id, allow)
            return self._state_locked()

    def cancel(self, *, conversation_id: object, run_id: object) -> dict[str, Any]:
        with self.lock:
            self._ensure_locked()
            self._check_target_locked(conversation_id or "")
            if not isinstance(run_id, str) or not run_id:
                raise RuntimeError("这次运行已结束或切换，请刷新后再停止。")
            self.session.cancel(expected_run_id=run_id)
            return self._state_locked()

    def teaching_action(self, action: object, *, conversation_id: object = None, mode_revision=None) -> dict[str, Any]:
        with self.lock:
            self._require_project_locked()
            self._check_target_locked(conversation_id, mode_revision)
            self.session.teaching_action(action)
            return self._state_locked()

    def submit_attempt(self, answer: object, *, conversation_id: object = None, expected_workspace=None,
                       paths=None, prediction=None, confidence=None, observed_result=None, mode_revision=None) -> dict[str, Any]:
        with self.lock:
            self._require_project_locked()
            self._assert_idle_locked()
            self._check_target_locked(conversation_id, mode_revision)
            self.session.require_teaching()
            artifacts = capture_artifacts(self._attachment_config_locked(expected_workspace), paths)
            self.session.send(answer, intent="attempt", artifacts=artifacts,
                              prediction=prediction, confidence=confidence,
                              observed_result=observed_result)
            return self._state_locked()

    def portfolio(self) -> dict[str, Any]:
        with self.lock:
            document = self._ensure_locked()
            return build_portfolio(document)

    def record_prediction(self, prediction, confidence=None, *, conversation_id=None, mode_revision=None):
        with self.lock, self.session.lock:
            self._require_project_locked()
            self._assert_idle_locked()
            self._check_target_locked(conversation_id, mode_revision)
            self.session.require_teaching()
            previous = self.session.lesson.export()
            try:
                self.session.lesson.record_prediction(prediction, confidence)
                self.session.checkpoint()
            except Exception:
                self.session.lesson.restore(previous)
                raise
            self.session.notify_state_change()
            return self._state_locked()

    def start_challenge(self, skill_id: object) -> dict[str, Any]:
        with self.lock:
            document = self._require_project_locked()
            self._assert_idle_locked()
            skills = build_portfolio(document)["skills"]
            skill = next((item for item in skills if item["skill_id"] == skill_id), None)
            if skill is None or not skill["challenge_due"]:
                raise ValueError("这项能力尚未到复验时间。")
            # Validate credentials before creating any new conversation.
            if not self.session.load_config().key_configured:
                raise ValueError("请先保存 API Key。")
            source = next((chat for chat in document["conversations"]
                           if chat["id"] == skill["source_conversation_id"]), None)
            if source is None:
                raise ValueError("原学习记录已不可用。")
            self.new_conversation(source["project_id"])
            self.session.lesson.prepare_challenge(skill["goal"], skill_id, skill["prior_tasks"],
                                                  available_after=skill["due_at"])
            self.session.send("开始隔日独立挑战。请依据当前教学记录，用 plan_learning 安排一道全新的 independent 练习和一道全新的 transfer 迁移题。先让我独立尝试，不提供答案。")
            return self._state_locked()

    def history(self, conversation_id: object, before: int, limit: int = 100) -> dict[str, Any]:
        with self.lock:
            self._ensure_locked()
            self._check_target_locked(conversation_id)
            if type(before) is not int or before < 1 or type(limit) is not int:
                raise ValueError("历史记录游标无效。")
            with self.session.lock:
                events = [dict(item) for item in self.session.events if item["id"] < before]
            page = events[-max(1, min(limit, 100)):]
            return {"conversation_id": conversation_id, "events": page,
                    "before": page[0]["id"] if page else before,
                    "has_more": len(events) > len(page)}

    def make_practice_copy(self, paths, *, conversation_id=None, mode_revision=None) -> dict[str, Any]:
        with self.lock:
            self._require_project_locked()
            self._assert_idle_locked()
            self._check_target_locked(conversation_id, mode_revision)
            workspace = create_practice(self.session.load_config(), paths, self.config_store.path.parent)
            try:
                return self.create_project({"name": "练习副本 · " + workspace.parent.name[:6],
                                            "workspace": str(workspace)})
            except Exception as exc:
                try:
                    saved = self.conversation_store.load()
                    if not any(item["workspace"] == str(workspace) for item in saved["projects"]):
                        discard_practice(workspace, self.config_store.path.parent)
                except (OSError, ConversationStoreError) as cleanup:
                    exc.add_note(f"练习临时目录未清理，请保留以便恢复：{cleanup}")
                raise

    def practice(self, *, reset=False, conversation_id=None, mode_revision=None) -> dict[str, Any]:
        with self.lock:
            self._require_project_locked()
            self._check_target_locked(conversation_id, mode_revision)
            if reset:
                self._assert_idle_locked()
            state = practice_state(self.session.load_config().workspace,
                                   self.config_store.path.parent, reset=reset)
            if reset:
                if not state["available"]:
                    raise ValueError("当前项目不是练习副本。")
                self.session.notify_state_change()
                return self._state_locked()
            return state
