# More Than Done

[English](README.md) | [简体中文](README.zh-CN.md)

**Version 0.2.6 · Windows desktop learning workspace**

More Than Done is an educational AI agent that helps you understand a task, try it yourself, receive feedback, and build the ability to work independently. It combines a local project workspace, streaming chat, and a learning plan whose progress is recorded by the application.

[0.2.6 release notes](RELEASE_NOTES_0.2.6.zh-CN.md) · [Version history](CHANGELOG.zh-CN.md) (Chinese)

## Features

- Select a folder as a project workspace and keep conversations under that project.
- Rename, pin, archive, restore, move, and delete conversations; manage projects from their context menus. Deleting a project removes its saved conversations, not the workspace files.
- Receive streaming model replies and inspect readable tool results, exit codes, timeouts, and command output.
- Answer the tutor's choice questions directly in the workspace chat, or choose **其他** (Other) to write your own answer.
- Follow small learning steps, submit your own attempts, request graded help, and advance after review. Assisted work is recorded separately from independent evidence.
- Reconnect moved project folders with **重新选择文件夹…** in the project menu. After an unsuccessful transfer check, **重新练习并检验** requests a new independent exercise and transfer task while preserving previous evidence.
- Read long code, tables, and messages inside their own scroll regions without widening the window.
- Choose an approval mode for file changes and commands. Inspect the detected shell and Python path in settings.
- Keep settings, project history, and learning records on the local machine.

## Use the Windows release

1. Download the Windows release ZIP from the [GitHub Releases page](https://github.com/oucdc/More-Than-Done/releases) and extract it to a writable folder.
2. Open `MoreThanDone.exe`. The app detects Microsoft Edge WebView2 before opening. If missing, it asks to install it, downloads the official Microsoft bootstrapper, verifies its Microsoft digital signature, shows setup progress, and opens the workspace after successful installation. Existing installations start directly. The packaged app can open without a separate Python installation; executing Python tasks still requires an available Python interpreter.
3. Open **设置与权限** to configure your API key, model, and service address. The code defaults to DeepSeek's API and the `deepseek-flash` model. A model must support tool calls to use workspace tools.
4. Create a project and choose its workspace folder. A new installation starts with no projects.

In **设置与权限**, choose **测试连接** to test the current model and unsaved settings with a short, fixed request. This can incur a small charge. Enter a fresh key when testing a changed Base URL. The desktop app checks GitHub for stable releases once a day at startup. You can check manually, skip a release or disable automatic checks. Preferences are stored in `data/updates.json`. Downloads and installation are manual.

Text drafts autosave locally after about a second of inactivity for each conversation and mode. Wait for the save indicator before closing. File selections must be made again after restart. Use `@` to choose workspace files for chat or a confirmed learning submission. Files selected with the local picker are for chat only.

To upgrade, close every running copy before replacing the executable. Keep the existing `data` folder beside the new executable to retain settings and conversations. Do not include that folder when sharing the app with another person.

First-time runtime installation needs internet access; this ZIP does not bundle a complete offline runtime. Failed setup provides the [Microsoft download page](https://developer.microsoft.com/microsoft-edge/webview2/#download-section). Install the Evergreen Standalone Installer x64 manually (it can be downloaded on another computer and copied over), then reopen the app. You do not need to open the Edge browser.

## Where archives are stored

Archived projects and conversations stay in `data/conversations.json` beside the EXE, marked as archived. Archiving does not move, compress, or copy the workspace folder; its files remain at the original location. Use **已归档** in the sidebar to restore records. Source runs use the source directory; `--data-dir` overrides the data directory. Archiving is not a backup: back up both `data` and workspace files. Never share personal `data` with a release because it can contain keys and private conversations.

## Answer choice questions

When the tutor asks a question with choices, pick one and click **提交答案** (Submit answer). Choose **其他** (Other) to open a text box for your own answer. You can also reply in the regular chat box. Use **提交我的尝试** to record a learning attempt.

## Web search

Enable Web Search in the workspace to let the assistant build queries from the current conversation. Follow-up questions carry forward the topic and relevant details. The assistant can run additional searches during the turn, and the workspace shows the queries and sources.

Search uses Exa and requires no separate search key. Turn it on again after switching conversations or modes or refreshing the page. Search is paused during independent practice, transfer exercises, and attempt review.

## Run from source

Version 0.2.0 adds artifact evidence and delayed challenges. Expand the artifact/prediction form to attach up to three UTF-8 workspace text files, each containing up to 20,000 characters. Submitting an attempt stores an immutable text snapshot, fingerprint, checks, and your explanation. Evidence cards remain available in the learning panel.

Record a prediction before performing a task, then add the observed result. The ability portfolio collects evidence across conversations and exports Markdown. A first mastery pass schedules a challenge for the following day. A successful delayed challenge schedules the next check seven days later.

Practice copies place selected text files in a separate project under the data directory's `practice` folder. You can inspect differences and restore those copied files. Earlier chat events are available through the history-loading button.

The desktop app and its native folder picker target Windows. Development and local tests have been verified with Python 3.12. Use an installed Python 3.12 interpreter; if `python` opens an installation prompt, use its full executable path or a working Python launcher.

From PowerShell in the source directory:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-desktop.txt
.\.venv\Scripts\python.exe -m desktop_app
```

Virtual-environment activation is optional. The settings page accepts an API key after startup. Alternatively, copy the empty template and edit the new local file:

```powershell
Copy-Item .env.example .env
```

Only put a real key in `.env` or the app's local settings. Keep `DEEPSEEK_API_KEY` empty in `.env.example`. `DEEPSEEK_MODEL` and `DEEPSEEK_BASE_URL` can also be set in `.env`.

Other entry points, after configuring `.env`:

```powershell
.\.venv\Scripts\python.exe -m web_ui --no-open
.\.venv\Scripts\python.exe -m main
```

The browser server listens on `127.0.0.1:8765` by default. Open `/workspace` for the project workspace; use `--port` to choose another port. The desktop window uses an automatically chosen loopback port internally.

## Test and build

Automated tests use fake model clients and do not require a live API key:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
node --check web/workspace.js
```

Node.js is only needed for the JavaScript syntax check. Native layout checks use Edge WebView2 and open a disposable test window:

```powershell
.\.venv\Scripts\python.exe -m scripts.verify_message_layout
```

Build the Windows executable and assemble a portable release package:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\build_desktop.ps1 -OutputDirectory .\dist\MoreThanDone-0.2.6-windows-x64
.\.venv\Scripts\python.exe -m scripts.package_release
```

The build script installs the desktop/build dependencies. The release directory contains the executable, instructions, and third-party license information; the ZIP and SHA-256 file are written under `dist`. Use the release/source packaging scripts rather than compressing your entire working folder.

## Data, privacy, and permissions

- `data/agent_config.json` may contain the API key in **plain text**. `.env` may also contain credentials. Neither file is an encrypted credential store.
- `data/conversations.json` contains project paths, chat messages, unsent text drafts, tool events, and learning records, including submitted attempt text. Drafts omit attachment contents and file selections. The CLI uses separate learning state and archives under `data`.
- Prompts, conversation content, and tool results needed for a task are sent to the configured model provider. Local storage does not mean that all processing is offline.
- The file tools protect credential files, and command environments remove common API-key variables. Command execution still runs with your operating-system user permissions; it is **not an OS sandbox**. Review operations before approving them and use full access only when you intend to allow it.
- Runtime records, environment files, virtual environments, build output, and local verification artifacts do not belong in a public source archive. Review staged files before every push. See [SECURITY.md](SECURITY.md).

The model supplies teaching content and qualitative reviews. The application records help usage and advancement, but it cannot guarantee that a model's assessment is correct. Check consequential output yourself.

## Source layout

| Path | Purpose |
| --- | --- |
| `agent/` | Model integration, workspace tools, permissions, and project/conversation management |
| `learning/` | Learning state, evidence, and progress rules |
| `storage/` | Local JSON persistence |
| `web/` | Desktop/browser interface and bundled UI dependencies |
| `scripts/` | Local checks, isolated previews, and packaging helpers |
| `tests/` | Automated regression tests using fake model responses |
| `desktop_app.py` | Native desktop entry point |
| `web_ui.py` | Loopback HTTP interface |

## License

Project code is provided under the [MIT License](LICENSE). Third-party components retain their own licenses; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Contributions should include a reproducible description and relevant tests, with no real credentials or private learner data.
