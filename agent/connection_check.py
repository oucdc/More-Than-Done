"""One small model request without saving settings or creating a conversation."""

import time

import httpx

from agent.agent_config import AgentConfigError, AgentConfigStore


def check_connection(config_store: AgentConfigStore, payload: object) -> dict:
    started = time.monotonic()
    model = ""

    def result(message, ok=False):
        return {"ok": ok, "message": message, "model": model,
                "elapsed_ms": round((time.monotonic() - started) * 1000)}

    try:
        current = config_store.load(require_workspace=False)
    except AgentConfigError:
        return result("无法读取本机模型配置，请检查设置。")
    model = current.model
    if not isinstance(payload, dict):
        return result("请检查连接设置。")
    key = payload.get("api_key", "")
    base = payload.get("base_url", current.base_url)
    if not isinstance(key, str) or not isinstance(base, str):
        return result("API Key 和 Base URL 必须是文本。")
    if payload.get("clear_api_key"):
        return result("请先取消勾选清除 API Key。")
    key, base = key.strip(), base.strip().rstrip("/")
    try:
        url = httpx.URL(base)
    except (httpx.InvalidURL, ValueError):
        return result("请检查 Base URL 格式。")
    if (url.scheme not in {"https", "http"} or not url.host or url.userinfo or url.query
            or url.fragment or "\\" in base or any(char.isspace() for char in base)):
        return result("请填写有效的 HTTP 或 HTTPS 服务地址。")
    if not key and base != current.base_url.rstrip("/"):
        return result("服务地址已更改，请重新输入该服务的 API Key 后测试。")
    key = key or current.api_key
    if not key:
        return result("请先输入 API Key。")

    # A single request with a fixed prompt. Never follow redirects with the key.
    try:
        response = httpx.post(
            base + "/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={"model": model, "messages": [{"role": "user", "content": "Reply only OK."}],
                  "max_tokens": 32, "stream": False, "thinking": {"type": "disabled"}},
            timeout=10.0, follow_redirects=False,
        )
    except httpx.TimeoutException:
        return result("连接超时，请检查网络后重试。")
    except (httpx.InvalidURL, ValueError, httpx.LocalProtocolError):
        return result("请检查 API Key 和 Base URL 格式。")
    except httpx.HTTPError:
        return result("无法连接模型服务，请检查网络和 Base URL。")

    if response.is_redirect:
        return result("服务返回了重定向，请直接填写最终的 Base URL。")
    if not response.is_success:
        errors = {
            400: "服务拒绝了请求，请检查模型名称和接口兼容性。",
            401: "API Key 无效，请检查后重试。",
            402: "账户余额不足，请检查账户状态。",
            403: "当前 API Key 无权访问此模型。",
            404: "找不到模型或接口，请检查模型名称和 Base URL。",
            422: "模型不支持当前请求参数，请检查接口兼容性。",
            429: "请求过于频繁或已超出配额，请稍后重试。",
        }
        return result(errors.get(response.status_code, f"模型服务异常（HTTP {response.status_code}）。"))

    try:
        content = response.json()["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError, ValueError):
        return result("服务响应格式无效，请检查 Base URL 和接口兼容性。")
    if not isinstance(content, str) or not content.strip():
        return result("模型响应为空，请检查模型设置。")
    return result("连接成功，模型可用。", ok=True)
