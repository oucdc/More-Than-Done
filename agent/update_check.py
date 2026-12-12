"""Check the official desktop release without downloading or running an update."""

from datetime import datetime
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import tempfile
import threading
from urllib.request import HTTPRedirectHandler, Request, build_opener

from config import APP_VERSION


_VERSION = re.compile(r"[0-9]{1,8}\.[0-9]{1,8}\.[0-9]{1,8}")
_LATEST = "https://api.github.com/repos/oucdc/More-Than-Done/releases/latest"
_MAX_BYTES = 256 * 1024


class _NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_open = build_opener(_NoRedirects()).open


def _latest() -> tuple[str, str]:
    request = Request(_LATEST, headers={"User-Agent": "MoreThanDone", "Accept": "application/vnd.github+json"})
    with _open(request, timeout=6) as response:
        raw = response.read(_MAX_BYTES + 1)
    if len(raw) > _MAX_BYTES:
        raise ValueError
    release = json.loads(raw)
    if not isinstance(release, dict) or release.get("draft") is not False or release.get("prerelease") is not False:
        raise ValueError
    tag = release.get("tag_name")
    if not isinstance(tag, str) or not tag.startswith("v") or not _VERSION.fullmatch(tag[1:]):
        raise ValueError
    version = tag[1:]
    assets = release.get("assets")
    name = f"MoreThanDone-{version}-windows-x64.zip"
    if not isinstance(assets, list) or not any(
        isinstance(item, dict) and item.get("name") == name and item.get("state") == "uploaded"
        for item in assets
    ):
        raise ValueError
    notes = release.get("body")
    if not isinstance(notes, str):
        return version, ""
    notes = re.sub(r"[\x00-\x09\x0b-\x1f\x7f\u202a-\u202e\u2066-\u2069\ud800-\udfff]", "", notes[:2000])
    notes = re.sub(r"<[^>]*>|\*\*|^#+\s*", "", notes, flags=re.MULTILINE)
    return version, notes.strip()[:600]


class UpdateChecker:
    def __init__(self, data_root: Path):
        self._path = data_root / "updates.json"
        self._lock = threading.Lock()
        self._checking = False
        self._prefs = {"auto": True, "skipped": "", "last_check": ""}
        try:
            saved = json.loads(self._path.read_text(encoding="utf-8"))
            if not isinstance(saved, dict) or type(saved.get("auto")) is not bool:
                raise ValueError
            self._prefs["auto"] = saved["auto"]
            skipped, last = saved.get("skipped"), saved.get("last_check")
            if isinstance(skipped, str) and _VERSION.fullmatch(skipped):
                self._prefs["skipped"] = skipped
            if isinstance(last, str) and last:
                self._prefs["last_check"] = datetime.fromisoformat(last).isoformat(timespec="seconds")
        except FileNotFoundError:
            pass
        except (OSError, ValueError, RecursionError):
            # Do not silently opt someone back in if their preferences cannot be read.
            self._prefs["auto"] = False

    def _save(self, **changes):
        prefs = {**self._prefs, **changes}
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=self._path.parent, delete=False) as output:
                temporary = Path(output.name)
                output.write(json.dumps(prefs).encode("utf-8"))
            os.replace(temporary, self._path)
            self._prefs = prefs
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def status(self) -> dict:
        return {"ok": True, "current": APP_VERSION, "message": "", **self._prefs}

    def configure(self, auto: bool | None = None, skip: str | None = None) -> dict:
        with self._lock:
            if (auto is not None and not isinstance(auto, bool)) or (
                skip is not None and (not isinstance(skip, str) or (skip and not _VERSION.fullmatch(skip)))
            ):
                return {**self.status(), "ok": False, "message": "更新设置无效。"}
            try:
                self._save(auto=self._prefs["auto"] if auto is None else auto,
                           skipped=self._prefs["skipped"] if skip is None else skip)
            except OSError:
                return {**self.status(), "ok": False, "message": "无法保存更新设置，请检查数据目录权限。"}
            return self.status()

    def check(self, automatic: bool = False) -> dict:
        empty = {"available": False, "version": "", "notes": "", "url": ""}
        with self._lock:
            now = datetime.now()
            if automatic and (not self._prefs["auto"] or self._prefs["last_check"][:10] == now.date().isoformat()):
                return {**self.status(), **empty}
            if self._checking:
                return {**self.status(), **empty, "ok": False, "message": "正在检查更新，请稍候。"}
            try:
                self._save(last_check=now.isoformat(timespec="seconds"))
            except OSError:
                return {**self.status(), **empty, "ok": False, "message": "无法记录检查时间，请检查数据目录权限。"}
            self._checking = True

        # Keep settings responsive while the desktop bridge waits for GitHub.
        try:
            version, notes = _latest()
        except (OSError, HTTPException, ValueError, RecursionError):
            return {**self.status(), **empty, "ok": False, "message": "无法获取 GitHub 正式发行版，请稍后重试。"}
        finally:
            with self._lock:
                self._checking = False

        state = self.status()
        if automatic and (not state["auto"] or state["skipped"] == version):
            return {**state, **empty}
        if tuple(map(int, version.split("."))) <= tuple(map(int, APP_VERSION.split("."))):
            return {**state, **empty, "message": "已是最新版本。"}
        return {**state, "available": True, "version": version, "notes": notes,
                "url": f"https://github.com/oucdc/More-Than-Done/releases/tag/v{version}"}
