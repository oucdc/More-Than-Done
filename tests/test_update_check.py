from datetime import datetime, timedelta
import io
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock

import pytest

from agent import update_check
from desktop_app import DesktopAPI


@pytest.fixture
def github(monkeypatch):
    monkeypatch.setattr(update_check, "APP_VERSION", "0.2.6")
    release = {
        "draft": False, "prerelease": False, "tag_name": "v0.2.10",
        "body": "# 标题\r\n**更新**<b>说明</b>\u202e" + "。" * 900,
        "html_url": "https://example.invalid",
        "assets": [{"state": "uploaded", "name": "MoreThanDone-0.2.10-windows-x64.zip"}],
    }
    request = Mock(side_effect=lambda *args, **kwargs: io.BytesIO(json.dumps(release).encode()))
    monkeypatch.setattr(update_check, "_open", request)
    return request, release


def test_desktop_bridge_only_opens_verified_release(monkeypatch, tmp_path, github):
    browser = Mock(return_value=True)
    monkeypatch.setattr("desktop_app.webbrowser.open", browser)
    api = DesktopAPI(tmp_path)
    assert api.update_status()["auto"]
    assert not api.open_release()
    browser.assert_not_called()
    assert api.check_updates(True)["available"]
    assert api.open_release()
    browser.assert_called_once_with("https://github.com/oucdc/More-Than-Done/releases/tag/v0.2.10")
    api.configure_updates(False, "0.2.10")
    assert not DesktopAPI(tmp_path).update_status()["auto"]


def test_official_release_check_respects_preferences_and_daily_limit(tmp_path, github):
    request, _ = github
    checker = update_check.UpdateChecker(tmp_path)
    assert checker.status()["auto"] is True
    request.assert_not_called()
    result = checker.check(automatic=True)
    assert result["available"] and result["current"] == "0.2.6" and result["version"] == "0.2.10"
    assert result["url"] == "https://github.com/oucdc/More-Than-Done/releases/tag/v0.2.10"
    assert result["notes"].startswith("标题\n更新说明。") and len(result["notes"]) <= 600
    assert request.call_args.args[0].full_url == "https://api.github.com/repos/oucdc/More-Than-Done/releases/latest"
    assert request.call_args.args[0].data is None and request.call_args.kwargs["timeout"] <= 10
    restored = update_check.UpdateChecker(tmp_path)
    assert restored.status()["last_check"] == result["last_check"]
    assert not restored.check(automatic=True)["available"]
    assert request.call_count == 1
    assert restored.configure(auto=False)["ok"]
    assert restored.check()["available"] and request.call_count == 2


def test_skip_only_suppresses_automatic_prompt_for_selected_version(tmp_path, github):
    request, _ = github
    checker = update_check.UpdateChecker(tmp_path)
    checker.configure(auto=False, skip="0.2.10")
    checker = update_check.UpdateChecker(tmp_path)
    assert not checker.check(automatic=True)["available"]
    request.assert_not_called()
    assert checker.configure(auto=True)["skipped"] == "0.2.10"
    assert not checker.check(automatic=True)["available"]
    assert checker.check()["available"] and request.call_count == 2
    checker.configure(skip="0.2.9")
    path = tmp_path / "updates.json"
    prefs = json.loads(path.read_text(encoding="utf-8"))
    prefs["last_check"] = (datetime.now() - timedelta(days=1)).isoformat()
    path.write_text(json.dumps(prefs), encoding="utf-8")
    assert update_check.UpdateChecker(tmp_path).check(automatic=True)["available"]


@pytest.mark.parametrize("version", ["0.2.6", "0.2.5", "0.1.99"])
def test_does_not_offer_an_older_build(tmp_path, github, version):
    _, release = github
    release["tag_name"] = f"v{version}"
    release["assets"][0]["name"] = f"MoreThanDone-{version}-windows-x64.zip"
    result = update_check.UpdateChecker(tmp_path).check()
    assert result["ok"] and not result["available"] and not result["url"]


@pytest.mark.parametrize("fields", [
    {"draft": True}, {"prerelease": True}, {"tag_name": "v0.2.10-rc1"},
    {"tag_name": "v1.2.3/redirect"}, {"assets": []}, {"assets": [{"name": "wrong.zip", "state": "uploaded"}]},
    {"body": "x" * (256 * 1024)},
])
def test_unusable_release_does_not_provide_a_link(tmp_path, github, fields):
    _, release = github
    release.update(fields)
    result = update_check.UpdateChecker(tmp_path).check()
    assert not result["ok"] and not result["available"] and not result["url"]


def test_network_failure_recorded_without_exposing_exception(tmp_path, github):
    request, _ = github
    request.side_effect = TimeoutError("internal details")
    result = update_check.UpdateChecker(tmp_path).check(automatic=True)
    assert not result["ok"] and result["last_check"] and "internal details" not in str(result)
    update_check.UpdateChecker(tmp_path).check(automatic=True)
    assert request.call_count == 1


def test_preferences_can_change_while_network_in_flight(tmp_path, github):
    request, release = github
    started, finish = threading.Event(), threading.Event()

    def wait(*args, **kwargs):
        started.set()
        assert finish.wait(5)
        return io.BytesIO(json.dumps(release).encode())

    request.side_effect = wait
    checker = update_check.UpdateChecker(tmp_path)
    with ThreadPoolExecutor(max_workers=1) as pool:
        result = pool.submit(checker.check, automatic=True)
        assert started.wait(5)
        assert not checker.check()["ok"] and request.call_count == 1
        checker.configure(auto=False)
        finish.set()
        assert not result.result()["available"]


def test_settings_validation_and_atomic_write_failure(tmp_path, monkeypatch, github):
    checker = update_check.UpdateChecker(tmp_path)
    assert not checker.configure(auto="no")["ok"]
    assert not checker.configure(skip="unsafe")["ok"]
    checker.configure(auto=False)
    monkeypatch.setattr(update_check.os, "replace", Mock(side_effect=PermissionError))
    result = checker.configure(auto=True)
    assert not result["ok"] and not result["auto"]
    assert not update_check.UpdateChecker(tmp_path).status()["auto"]
    assert list(tmp_path.iterdir()) == [tmp_path / "updates.json"]
