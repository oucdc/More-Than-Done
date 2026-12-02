"""Task plans proposed by the model and operation facts observed by the app."""

from copy import deepcopy
from pathlib import Path
from uuid import uuid4
import json

from agent.guidance_tools import definition


STEP_STATUSES = ["pending", "in_progress", "completed", "blocked", "skipped"]
TASK_TOOL = definition("update_task_plan", "保存做事目标、约束、验收标准和进度。步骤状态和说明是你的判断；据实际工具结果报告验证，未验证要如实标明。用户修改要求后更新计划。", {
    "goal": {"type": "string", "maxLength": 1200},
    "constraints": {"type": "array", "maxItems": 8, "items": {"type": "string", "maxLength": 300}},
    "acceptance": {"type": "array", "maxItems": 8, "items": {"type": "string", "maxLength": 300}},
    "steps": {"type": "array", "maxItems": 10, "items": {"type": "object", "properties": {
        "title": {"type": "string", "maxLength": 200},
        "status": {"type": "string", "enum": STEP_STATUSES},
    }, "required": ["title", "status"], "additionalProperties": False}},
    "report": {"type": "string", "maxLength": 900},
}, ["goal", "steps"])
WORKSPACE_TOOLS = frozenset({"list_dir", "read_file", "grep", "write_file", "run_command"})


def _text(value, limit, *, required=False):
    if not isinstance(value, str) or len(value) > limit or (required and not value.strip()):
        raise ValueError("任务计划的文本字段无效或过长。")
    return value.strip()


def _text_list(value):
    if not isinstance(value, list) or len(value) > 8:
        raise ValueError("约束和验收条件最多各 8 项。")
    return [_text(item, 300, required=True) for item in value]


def _plan(values):
    keys = {"goal", "constraints", "acceptance", "steps", "report"}
    if not isinstance(values, dict) or not {"goal", "steps"} <= values.keys() <= keys:
        raise ValueError("请提供有效的任务目标和步骤。")
    steps = values["steps"]
    if not isinstance(steps, list) or len(steps) > 10:
        raise ValueError("任务计划最多 10 步。")
    result = []
    for step in steps:
        if not isinstance(step, dict) or set(step) != {"title", "status"} or step["status"] not in STEP_STATUSES:
            raise ValueError("任务步骤或状态无效。")
        result.append({"title": _text(step["title"], 200, required=True), "status": step["status"]})
    return {"goal": _text(values["goal"], 1200, required=True),
            "constraints": _text_list(values.get("constraints", [])),
            "acceptance": _text_list(values.get("acceptance", [])),
            "steps": result, "report": _text(values.get("report", ""), 900)}


def _path_label(arguments, tool):
    raw = arguments.get("cwd" if tool == "run_command" else "path", ".")
    if not isinstance(raw, str) or len(raw) > 500 or any(ord(c) < 32 for c in raw):
        return ""
    # Keep a path label only. Never copy command arguments or file contents here.
    from agent.tools import is_sensitive_path
    return "" if is_sensitive_path(Path(raw)) else raw


class TaskState:
    def __init__(self, value=None, *, restore=False):
        if value is None:
            value = {"plan": None, "operations": []}
        if not isinstance(value, dict) or not isinstance(value.get("operations"), list):
            raise ValueError("任务记录格式无效。")
        self.plan = deepcopy(value.get("plan"))
        if self.plan is not None:
            if not isinstance(self.plan, dict) or not isinstance(self.plan.get("workspace"), str):
                raise ValueError("任务计划工作区无效。")
            _plan({k: v for k, v in self.plan.items() if k not in {"workspace", "source"}})
        self.operations = deepcopy(value["operations"])
        self.request_ref = value.get("request_ref")
        self.request_workspace = value.get("request_workspace")
        if self.request_ref is not None and (not isinstance(self.request_ref, str) or not isinstance(self.request_workspace, str)):
            raise ValueError("任务请求引用格式无效。")
        for operation in self.operations:
            if (not isinstance(operation, dict) or not isinstance(operation.get("name"), str)
                    or operation["name"] not in WORKSPACE_TOOLS or not isinstance(operation.get("workspace"), str)):
                raise ValueError("工具记录格式无效。")
            if restore and operation.get("status") == "pending":
                operation["status"] = "unknown" if operation.get("started") else "not_started"

    def export(self):
        return {"plan": deepcopy(self.plan), "operations": deepcopy(self.operations),
                "request_ref": self.request_ref, "request_workspace": self.request_workspace}

    def record_request(self, ref, workspace):
        if self.request_ref is None or self.request_workspace != str(workspace):
            self.request_ref = ref
            self.request_workspace = str(workspace)

    def update_plan(self, values, *, workspace, source):
        self.plan = {**_plan(values), "workspace": str(workspace), "source": source}

    def begin(self, tool, arguments, *, workspace, mode, call_ref):
        record = {"id": uuid4().hex, "name": tool, "workspace": str(workspace), "actor": "assistant",
                  "mode": mode, "path": _path_label(arguments, tool), "call_ref": call_ref,
                  "status": "pending", "started": False}
        self.operations.append(record)
        return record

    @staticmethod
    def finish(record, result, result_ref):
        result = json.loads(result)
        record["result_ref"] = result_ref
        for field in ("cancelled", "timed_out", "truncated", "output_truncated", "bytes", "execution"):
            if field in result:
                record[field] = result[field]
        code = result.get("returncode")
        if type(code) is int:
            record["exit_code"] = code
        if result.get("cancelled"):
            status = "cancelled"
        elif result.get("timed_out") or code not in (0, None):
            status = "failed"
        elif result.get("ok") is True:
            status = "success"
        else:
            status = "denied" if result.get("denied") else "error"
        record["status"] = status

    def public(self, workspace):
        root = str(workspace)
        current = self.plan if self.plan and self.plan["workspace"] == root else None
        result = {key: deepcopy(value) for key, value in (current or {}).items() if key != "workspace"}
        if current:
            result["plan_source"] = "model"
        if self.request_workspace == root:
            result["request_ref"] = self.request_ref
        result["historical_plan"] = self.plan is not None and current is None
        result["operations"] = [
            {**item, "historical": item["workspace"] != root}
            for item in deepcopy(self.operations[-10:])
        ]
        return result
