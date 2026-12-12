const $ = (selector) => document.querySelector(selector);

const els = {
  newChat: $("#new-chat"),
  addProject: $("#add-project"),
  projectList: $("#project-list"),
  projectMenu: $("#project-context-menu"),
  renameProjectMenu: $("#rename-project-menu"), pinProjectMenu: $("#pin-project-menu"),
  relocateProjectMenu: $("#relocate-project-menu"), projectDialogTitle: $("#project-dialog-title"),
  pinProjectLabel: $("#pin-project-label"), archiveProjectMenu: $("#archive-project-menu"), deleteProjectMenu: $("#delete-project-menu"),
  renameProjectDialog: $("#rename-project-dialog"), renameProjectInput: $("#rename-project-input"), confirmRenameProject: $("#confirm-rename-project"),
  deleteProjectDialog: $("#delete-project-dialog"), deleteProjectName: $("#delete-project-name"), deleteProjectNote: $("#delete-project-note"), confirmDeleteProject: $("#confirm-delete-project"),
  conversationMenu: $("#conversation-context-menu"),
  deleteConversationMenu: $("#delete-conversation-menu"),
  renameConversationMenu: $("#rename-conversation-menu"),
  pinConversationMenu: $("#pin-conversation-menu"),
  pinConversationLabel: $("#pin-conversation-label"),
  archiveConversationMenu: $("#archive-conversation-menu"),
  moveConversationMenu: $("#move-conversation-menu"),
  renameConversationDialog: $("#rename-conversation-dialog"),
  renameConversationInput: $("#rename-conversation-input"),
  confirmRenameConversation: $("#confirm-rename-conversation"),
  moveConversationDialog: $("#move-conversation-dialog"),
  moveConversationSelect: $("#move-conversation-select"),
  confirmMoveConversation: $("#confirm-move-conversation"),
  openArchived: $("#open-archived"),
  archivedCount: $("#archived-count"),
  archivedDialog: $("#archived-conversations-dialog"),
  archivedList: $("#archived-conversations-list"),
  closeArchived: $("#close-archived"),
  deleteConversationDialog: $("#delete-conversation-dialog"),
  deleteConversationName: $("#delete-conversation-name"),
  confirmDeleteConversation: $("#confirm-delete-conversation"),
  projectName: $("#project-name"),
  projectPath: $("#project-path"),
  conversationTime: $("#conversation-time"),
  modeTeach: $("#mode-teach"), modeDo: $("#mode-do"),
  welcomeTitle: $("#welcome-title"), welcomeDescription: $("#welcome-description"),
  teachWelcomeChips: $("#teach-welcome-chips"), doWelcomeChips: $("#do-welcome-chips"),
  teachingNavigation: $("#teaching-navigation"), taskNavigation: $("#task-navigation"),
  taskStatus: $("#task-status"), taskGoal: $("#task-goal"), taskAcceptance: $("#task-acceptance"),
  taskAcceptanceSection: $("#task-acceptance-section"), taskSteps: $("#task-steps"), taskStepsSection: $("#task-steps-section"),
  taskOperations: $("#task-operations"), taskOperationsSection: $("#task-operations-section"),
  taskReport: $("#task-report"), taskReportSection: $("#task-report-section"),
  retainedLearning: $("#retained-learning"), retainedLearningNote: $("#retained-learning-note"), viewRetainedLearning: $("#view-retained-learning"),
  modelSelect: $("#model-select"),
  reasoningSelect: $("#reasoning-select"),
  permissionsButton: $("#permissions-button"),
  permissionSummary: $("#permission-summary"),
  permissionMenu: $("#permission-menu"),
  permissionMenuNote: $("#permission-menu-note"),
  settingsPermissionSummary: $("#settings-permission-summary"),
  runStatus: $("#run-status"),
  connectionStatus: $("#connection-status"),
  jumpLatest: $("#jump-latest"),
  environmentShell: $("#environment-shell"),
  environmentPython: $("#environment-python"),
  environmentNote: $("#environment-note"),
  apiStatus: $("#api-status"),
  chatViewport: $("#chat-viewport"),
  chat: $("#chat"),
  welcome: $("#welcome"),
  emptyProjectState: $("#empty-project-state"),
  createFirstProject: $("#create-first-project"),
  messages: $("#messages"),
  approval: $("#approval"),
  approvalTool: $("#approval-tool"),
  approvalArgs: $("#approval-args"),
  approvalContext: $("#approval-context"),
  approvalReason: $("#approval-reason"),
  approvalRaw: $("#approval-raw"),
  approve: $("#approve"),
  reject: $("#reject"),
  chatForm: $("#chat-form"),
  message: $("#message"),
  draftStatus: $("#draft-status"),
  webSearch: $("#web-search"),
  addAttachment: $("#add-attachment"), attachmentInput: $("#attachment-input"),
  attachmentChips: $("#attachment-chips"), attachmentPicker: $("#attachment-picker"),
  attachmentStatus: $("#attachment-status"), attachmentResults: $("#attachment-results"),
  send: $("#send"),
  cancel: $("#cancel"),
  openSettings: $("#open-settings"),
  settingsDialog: $("#settings-dialog"),
  settingsForm: $("#settings-form"),
  settingsContextWindow: $("#settings-context-window"),
  settingsApiKey: $("#settings-api-key"),
  settingsBaseUrl: $("#settings-base-url"),
  settingsWorkspace: $("#settings-workspace"),
  settingClearKey: $("#setting-clear-key"),
  saveSettings: $("#save-settings"),
  testConnection: $("#test-connection"), connectionResult: $("#connection-result"),
  updateSection: $("#desktop-updates"), autoUpdates: $("#auto-updates"), checkUpdates: $("#check-updates"),
  updateResult: $("#update-result"), updateBadge: $("#update-badge"), releasePreview: $("#release-preview"),
  projectDialog: $("#project-dialog"),
  projectForm: $("#project-form"),
  projectNameInput: $("#project-name-input"),
  projectWorkspaceInput: $("#project-workspace-input"),
  createProject: $("#create-project"),
  chooseWorkspace: $("#choose-workspace"),
  toggleSidebar: $("#toggle-sidebar"),
  toggleLesson: $("#toggle-lesson"),
  toastStack: $("#toast-stack"),
  submitAttempt: $("#submit-attempt"),
  lessonMode: $("#lesson-mode"),
  lessonEmpty: $("#lesson-empty"),
  lessonContent: $("#lesson-content"),
  lessonGoal: $("#lesson-goal"),
  lessonProgressText: $("#lesson-progress-text"),
  lessonProgress: $("#lesson-progress"),
  lessonSteps: $("#lesson-steps"),
  currentStep: $("#current-step"),
  stepTitle: $("#step-title"),
  stepPosition: $("#step-position"),
  stepTransitionNote: $("#step-transition-note"),
  reviewPendingAttempt: $("#review-pending-attempt"),
  stepTask: $("#step-task"),
  stepCriteria: $("#step-criteria"),
  assistanceNote: $("#assistance-note"),
  nextStep: $("#next-step"),
  retryLearning: $("#retry-learning"),
  learningFeedback: $("#learning-feedback"),
  lessonSummary: $("#lesson-summary"),
  attemptEvidence: $("#attempt-evidence"), evidencePaths: $("#evidence-paths"),
  attemptPrediction: $("#attempt-prediction"), attemptConfidence: $("#attempt-confidence"),
  recordPrediction: $("#record-prediction"), predictionStatus: $("#prediction-status"),
  attemptObservedResult: $("#attempt-observed-result"), evidenceCards: $("#evidence-cards"),
  loadHistory: $("#load-history"), openPortfolio: $("#open-portfolio"),
  portfolioDialog: $("#portfolio-dialog"), closePortfolio: $("#close-portfolio"),
  portfolioSummary: $("#portfolio-summary"), portfolioList: $("#portfolio-list"),
  refreshPortfolio: $("#refresh-portfolio"), exportPortfolio: $("#export-portfolio"),
  portfolioExport: $("#portfolio-export"), createPracticeCopy: $("#create-practice-copy"),
  viewPracticeDiff: $("#view-practice-diff"), practiceDialog: $("#practice-dialog"),
  practiceSummary: $("#practice-summary"), practiceDiffs: $("#practice-diffs"),
  closePractice: $("#close-practice"), resetPractice: $("#reset-practice"),
};

const STATUS_LABELS = {
  idle: "等待你的下一步",
  running: "导师回应中",
  waiting_approval: "等待批准",
  error: "错误",
};

const ui = {
  data: null,
  retiredEpochs: new Set(),
  reviewingAttempt: false,
  syncing: false,
  lastChatKey: "",
  polling: false,
  toolCards: new Map(),
  pollTimer: null,
  lastLessonKey: "",
  sidebarKey: "",
  expanded: new Map(),
  chatStructure: "",
  renderedEvents: new Map(),
  eventSource: null,
  contextProjectId: null, editingProjectId: null, deleteProjectId: null, deletingProject: false,
  contextConversationId: null,
  deleteConversationId: null,
  deleting: false,
  editingConversationId: null,
  drafts: new Map(),
  filesToReselect: new Set(),
  queueDraft, draftTimer: null, draftWrite: Promise.resolve(),
  attachmentDrafts: new Map(),
  attachmentWorkspaces: new Map(),
  mention: null,
  filePickerTarget: null,
  choiceCards: new Map(),
  choiceDrafts: new Map(),
  activeChoiceCard: null,
  pendingSend: false,
  switchingMode: false,
  composing: false,
  unread: false,
  streamConnected: false,
  toolDetails: new Set(),
  evidenceDrafts: new Map(), evidenceConversationId: null, evidenceStepKey: null,
  historyEvents: new Map(), historyConversationId: null, historyEpoch: null, historyHasMore: null, historyRequest: null,
  portfolio: null, portfolioLoading: false, challengeLoading: false,
  practiceLoading: false, practiceContext: null,
};

function scrollRegion(node, label) {
  node.tabIndex = 0;
  node.setAttribute("role", "region");
  node.setAttribute("aria-label", label);
  return node;
}

function markdown(node, value) {
  // Streaming replaces Markdown nodes. Retain the reader's position inside
  // each code/table region independently from the outer conversation scroll.
  const savedScroll = [".code-block pre", ".table-scroll"].map(selector => ({
    selector,
    positions: [...node.querySelectorAll(selector)].map(region => ({
      left: region.scrollLeft, top: region.scrollTop,
      focused: document.activeElement === region,
    })),
  }));
  const source = String(value || "");
  if (!window.marked || !window.DOMPurify) {
    node.textContent = source;
    return;
  }
  node.innerHTML = DOMPurify.sanitize(marked.parse(source, { breaks: true }), {
    USE_PROFILES: { html: true },
    FORBID_TAGS: ["img", "style", "form", "input", "iframe", "object", "video", "audio"],
    FORBID_ATTR: ["style"],
  });
  for (const link of node.querySelectorAll("a")) {
    link.target = "_blank";
    link.rel = "noopener noreferrer";
  }
  for (const block of node.querySelectorAll("pre")) {
    const copy = document.createElement("button");
    copy.type = "button";
    copy.className = "copy-code";
    copy.textContent = "复制代码";
    const code = block.querySelector("code")?.textContent || block.textContent;
    copy.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(code); copy.textContent = "已复制"; }
      catch { toast("当前窗口无法访问剪贴板，请手动选择代码。", true); }
    });
    const wrapper = document.createElement("div");
    wrapper.className = "code-block";
    const toolbar = document.createElement("div");
    toolbar.className = "code-block-toolbar";
    const label = document.createElement("span");
    label.textContent = "代码 / 文本";
    toolbar.append(label, copy);
    block.before(wrapper);
    wrapper.append(toolbar, block);
    scrollRegion(block, "代码内容，可横向或纵向滚动");
  }
  for (const table of node.querySelectorAll("table")) {
    const wrapper = scrollRegion(document.createElement("div"), "表格内容，可横向或纵向滚动");
    wrapper.className = "table-scroll";
    table.before(wrapper);
    wrapper.append(table);
  }
  for (const group of savedScroll) {
    const regions = node.querySelectorAll(group.selector);
    group.positions.forEach((position, index) => {
      const region = regions[index];
      if (!region) return;
      region.scrollLeft = position.left;
      region.scrollTop = position.top;
      if (position.focused) region.focus({preventScroll: true});
    });
  }
}

function toast(message, isError = false) {
  const node = document.createElement("div");
  node.className = `toast${isError ? " error" : ""}`;
  node.textContent = message;
  els.toastStack.append(node);
  window.setTimeout(() => node.remove(), 4200);
}

let csrfToken = "";
async function api(path, options = {}) {
  if (options.method && options.method !== "GET" && !csrfToken) {
    const security = await fetch("/api/security").then(response => response.json());
    csrfToken = security.csrf_token;
  }
  let response;
  try {
    response = await fetch(path, {
      ...options,
      headers: { "Content-Type": "application/json", "X-MTD-CSRF": csrfToken, ...(options.headers || {}) },
    });
  } catch { throw new Error("无法连接本机服务，请检查桌面程序是否仍在运行。你的输入已保留。"); }
  let body = {};
  try {
    body = await response.json();
    if (body.csrf_token) csrfToken = body.csrf_token;
  } catch {
    throw new Error(`本机服务返回了无法读取的内容（${response.status}）。你的输入已保留。`);
  }
  if (!response.ok) {
    throw new Error(body.error || `请求失败（${response.status}）`);
  }
  return body;
}

function shortTime(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  const now = new Date();
  if (date.toDateString() === now.toDateString()) {
    return date.toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" });
  }
  return date.toLocaleDateString("zh-CN", { month: "2-digit", day: "2-digit" });
}

function pretty(value) {
  if (typeof value !== "string") return JSON.stringify(value, null, 2);
  try {
    return JSON.stringify(JSON.parse(value), null, 2);
  } catch {
    return value;
  }
}

function isBusy(status, compacting = ui.data?.compacting) {
  return status === "running" || status === "waiting_approval" || status === "compacting" || Boolean(compacting);
}

function resizeComposer() {
  els.message.style.height = "0px";
  const height = Math.min(180, Math.max(54, els.message.scrollHeight));
  els.message.style.height = `${height}px`;
  els.message.style.overflowY = els.message.scrollHeight > height ? "auto" : "hidden";
}

function setConnection(status, text) {
  els.connectionStatus.className = `connection-status ${status}`;
  els.connectionStatus.textContent = text;
}

function updateScrollPosition(follow = false) {
  if (follow) els.chatViewport.scrollTop = els.chatViewport.scrollHeight;
  const nearBottom = els.chatViewport.scrollHeight - els.chatViewport.scrollTop - els.chatViewport.clientHeight < 100;
  if (nearBottom) ui.unread = false;
  els.jumpLatest.hidden = !ui.unread || nearBottom;
}

function renderEnvironment(environment = {}) {
  if (ui.data?.workspace_error) {
    els.environmentShell.textContent = "工作区不可用";
    els.environmentPython.textContent = "重新选择文件夹后检测";
    els.environmentNote.textContent = ui.data.workspace_error;
    return;
  }
  if (!ui.data?.active_project) {
    els.environmentShell.textContent = "选择项目后显示";
    els.environmentPython.textContent = "选择项目后检测";
    els.environmentNote.textContent = "";
    return;
  }
  environment ||= {};
  els.environmentShell.textContent = environment.shell || "暂未提供";
  els.environmentPython.textContent = environment.python || "未检测到可用 Python";
  const source = ({workspace: "项目虚拟环境", active_environment: "当前环境", path: "系统命令路径", registry: "系统安装记录", known_installation: "常见安装位置", application_runtime: "应用运行环境"})[environment.python_source] || "本机环境";
  els.environmentNote.textContent = environment.python
    ? `检测位置：${source}`
    : "可在工作区创建 .venv，或安装 Python 后重新启动应用。";
}

/* ---------- state application ---------- */

function composerDraftKey(data = ui.data) {
  return data?.active_conversation_id ? `${data.active_conversation_id}|${data.agent_mode || "teach"}` : null;
}

function queueDraft(immediate = false) {
  if (!composerDraftKey()) return;
  clearTimeout(ui.draftTimer);
  els.draftStatus.textContent = ui.filesToReselect.has(composerDraftKey()) ? "请重新选择文件" : "";
  ui.draftTimer = setTimeout(flushDraft, 1000);
  if (immediate === true) flushDraft();
}

function flushDraft() {
  if (!ui.draftTimer) return;
  clearTimeout(ui.draftTimer);
  ui.draftTimer = null;
  const key = composerDraftKey();
  const mode = ui.data.agent_mode || "teach";
  const draft = {text: els.message.value};
  if (mode === "teach") {
    draft.step_id = ui.data.lesson?.current_step?.id || "";
    if (!els.attemptPrediction.readOnly) {
      draft.prediction = els.attemptPrediction.value;
      draft.confidence = els.attemptConfidence.value;
    }
    draft.observed_result = els.attemptObservedResult.value;
  }
  // A recovered draft must never read an old path or silently reattach a private local file.
  const selected = ui.attachmentDrafts.get(key)?.length || (mode === "teach" && els.evidencePaths.value.trim());
  if (selected || !(draft.text || draft.prediction || draft.confidence || draft.observed_result)) ui.filesToReselect.delete(key);
  draft.reselect_files = Boolean(selected || ui.filesToReselect.has(key));
  const body = JSON.stringify({conversation_id: ui.data.active_conversation_id, mode, draft});
  const hasContent = draft.text || draft.prediction || draft.confidence || draft.observed_result || draft.reselect_files;
  // Serialize writes so an older autosave cannot arrive after a successful send.
  const write = ui.draftWrite.then(() => api("/api/workspace/draft", {
    method: "POST", body, keepalive: new Blob([body]).size < 64000,
  })).then(() => {
    if (ui.draftWrite !== write || ui.draftTimer || key !== composerDraftKey()) return;
    els.draftStatus.className = "draft-status";
    const reminder = ui.filesToReselect.has(key) ? " · 请重新选择文件" : " · 重启后需重新选择文件";
    els.draftStatus.textContent = hasContent ? "草稿已保存到本机" + (draft.reselect_files ? reminder : "") : "";
  }).catch(() => {
    if (key !== composerDraftKey()) { toast("上一份草稿未能保存到本机。", true); return; }
    els.draftStatus.className = "draft-status error";
    els.draftStatus.textContent = "草稿保存失败，请在关闭前复制文字。";
  });
  ui.draftWrite = write;
}

function syncAttachmentWorkspace(data) {
  const id = data.active_conversation_id;
  const workspace = data.active_project?.workspace;
  if (!id || !workspace) return false;
  // An inactive conversation may have moved since we last opened its drafts.
  const previous = ui.attachmentWorkspaces.get(id);
  ui.attachmentWorkspaces.set(id, workspace);
  if (!previous || previous === workspace) return false;
  let removed = false;
  for (const mode of ["teach", "do"]) {
    const key = id + "|" + mode;
    if (ui.attachmentDrafts.get(key)?.length) removed = true;
    ui.attachmentDrafts.delete(key);
  }
  for (const [key, draft] of ui.evidenceDrafts) {
    if (key.startsWith(id + "|") && draft.paths) {
      draft.paths = "";
      removed = true;
    }
  }
  if (ui.evidenceConversationId === id && els.evidencePaths.value) {
    els.evidencePaths.value = "";
    removed = true;
  }
  if (removed) toast("工作区已变更。已保留文字，请重新选择附件和作品文件。");
  return true;
}

function applyState(data) {
  if (ui.retiredEpochs.has(data.state_epoch)) return;
  if (ui.data?.state_epoch === data.state_epoch && (data.version ?? 0) < (ui.data?.version ?? 0)) return;
  if (data.csrf_token) csrfToken = data.csrf_token;
  if (ui.data?.state_epoch && ui.data.state_epoch !== data.state_epoch) ui.retiredEpochs.add(ui.data.state_epoch);
  const previousDraft = composerDraftKey();
  const nextDraft = composerDraftKey(data);
  if (previousDraft !== nextDraft || ui.data?.state_epoch !== data.state_epoch) els.webSearch.checked = false;
  if (previousDraft !== nextDraft) {
    flushDraft();
    if (previousDraft) ui.drafts.set(previousDraft, els.message.value);
    const saved = !ui.drafts.has(nextDraft) && data.draft;
    els.message.value = ui.drafts.get(nextDraft) ?? (saved?.text || "");
    els.draftStatus.className = "draft-status";
    els.draftStatus.textContent = "";
    if (saved && Object.keys(saved).length) {
      if (saved.reselect_files) ui.filesToReselect.add(nextDraft);
      els.draftStatus.textContent = "已恢复上次草稿";
      const step = data.lesson?.current_step?.id || "";
      if ((saved.step_id || "") === step && (saved.prediction || saved.confidence || saved.observed_result)) {
        const key = data.active_conversation_id + "|" + step;
        ui.evidenceDrafts.set(key, saved);
        if (ui.evidenceStepKey === key) ui.evidenceStepKey = null;
      }
    }
    if (ui.filesToReselect?.has(nextDraft)) els.draftStatus.textContent = "已恢复草稿，请重新选择文件";
    resizeComposer();
  }
  const workspaceChanged = syncAttachmentWorkspace(data);
  ui.data = data;
  if (previousDraft !== nextDraft || workspaceChanged) {
    closeAttachmentPicker();
    renderAttachments();
    if (workspaceChanged) ui.queueDraft?.();
  }
  const config = data.config || {};
  const busy = isBusy(data.status);
  if (busy || (ui.contextConversationId && !data.conversations?.some(item => item.id === ui.contextConversationId))) closeConversationMenu();
  if (busy || (ui.contextProjectId && !data.projects?.some(item => item.id === ui.contextProjectId))) closeProjectMenu();
  els.confirmDeleteConversation.disabled = busy || ui.deleting;
  els.confirmDeleteProject.disabled = busy || ui.deletingProject;
  els.confirmRenameProject.disabled = busy;
  if (els.deleteConversationDialog.open && !data.conversations?.some(item => item.id === ui.deleteConversationId)) {
    els.deleteConversationDialog.close();
  }
  if (els.deleteProjectDialog.open && !data.projects?.some(item => item.id === ui.deleteProjectId)) els.deleteProjectDialog.close();
  if (els.renameProjectDialog.open && !data.projects?.some(item => item.id === ui.editingProjectId)) els.renameProjectDialog.close();

  renderSidebar(data, busy);
  renderTopbar(data, config, busy);
  renderChat(data);
  const hasProject = Boolean(data.active_project);
  document.body.classList.toggle("no-active-project", !hasProject);
  els.emptyProjectState.hidden = hasProject;
  els.createFirstProject.disabled = busy;
  for (const button of document.querySelectorAll(".welcome-chips button")) button.disabled = busy || !hasProject;
  renderApproval(data.pending);
  renderStatus(data);
  renderConfigState(config);
  renderLesson(data.lesson, busy);
  renderMode(data, busy);
  renderArchived(data, busy);
  renderEnvironment(data.environment);
  if (!els.settingsDialog.open) {
    els.settingsWorkspace.textContent = data.active_project?.workspace || "未选择";
  }
}

function renderSidebar(data, busy) {
  const key = JSON.stringify([data.projects, data.conversations, data.active_project_id, data.active_conversation_id, busy, [...ui.expanded]]);
  if (key === ui.sidebarKey) return;
  ui.sidebarKey = key;
  els.projectList.replaceChildren();
  const projects = Array.isArray(data.projects) ? data.projects : [];
  const conversations = Array.isArray(data.conversations) ? data.conversations : [];
  if (!projects.length) {
    const empty = document.createElement("p");
    empty.className = "side-empty project-empty-note";
    empty.textContent = "暂无项目，点击 ＋ 创建。";
    els.projectList.append(empty);
  }
  for (const project of [...projects].sort((a, b) => Number(b.pinned) - Number(a.pinned))) {
    const group = document.createElement("section");
    group.className = "project-group";
    group.dataset.projectId = project.id;
    const expanded = ui.expanded.get(project.id) ?? true;
    const row = document.createElement("div");
    row.className = "project-row";
    const button = document.createElement("button");
    button.type = "button";
    button.className = `project-item${project.id === data.active_project_id ? " active" : ""}`;
    button.disabled = busy;
    button.title = project.workspace;
    button.dataset.projectId = project.id;
    button.setAttribute("aria-expanded", String(expanded));
    const icon = document.createElement("span");
    icon.className = "folder-icon";
    icon.setAttribute("aria-hidden", "true");
    icon.textContent = expanded ? "▾" : "▸";
    const copy = document.createElement("span");
    copy.className = "project-item-copy";
    const name = document.createElement("span");
    name.className = "project-item-name";
    name.textContent = project.name;
    copy.append(name);
    button.append(icon, copy);
    if (project.pinned) { const pin = document.createElement("span"); pin.className = "conversation-pin"; pin.textContent = "⌖"; pin.setAttribute("aria-hidden", "true"); button.append(pin); }
    button.addEventListener("contextmenu", event => { event.preventDefault(); openProjectMenu(project.id, event.clientX, event.clientY); });
    button.addEventListener("keydown", event => { if (event.key === "ContextMenu" || (event.shiftKey && event.key === "F10")) { event.preventDefault(); const rect = button.getBoundingClientRect(); openProjectMenu(project.id, rect.left, rect.bottom); } });
    button.addEventListener("click", () => {
      ui.expanded.set(project.id, project.id === ui.data.active_project_id ? !expanded : true);
      if (project.id !== ui.data.active_project_id) selectProject(project.id);
      else renderSidebar(ui.data, isBusy(ui.data.status));
    });
    const add = document.createElement("button");
    add.type = "button";
    add.className = "icon-button project-add-chat";
    add.title = `在 ${project.name} 中新建对话`;
    add.setAttribute("aria-label", add.title);
    add.textContent = "＋";
    add.disabled = busy;
    add.addEventListener("click", () => newConversation(project.id));
    row.append(button, add);
    group.append(row);
    const list = document.createElement("div");
    list.className = "conversation-list";
    list.hidden = !expanded;
    for (const conversation of conversations.filter(chat => chat.project_id === project.id).sort((a, b) => Number(b.pinned) - Number(a.pinned))) {
      const chat = document.createElement("button");
      chat.type = "button";
      chat.className = `conversation-item${conversation.id === data.active_conversation_id ? " active" : ""}`;
      chat.disabled = busy;
      chat.title = conversation.title || "新对话";
      chat.dataset.conversationId = conversation.id;
      if (conversation.id === data.active_conversation_id) chat.setAttribute("aria-current", "page");
      const title = document.createElement("span");
      title.className = "conversation-title";
      title.textContent = conversation.title || "新对话";
      if (conversation.pinned) {
        const pin = document.createElement("span");
        pin.className = "conversation-pin";
        pin.setAttribute("aria-hidden", "true");
        pin.textContent = "⌖";
        chat.append(pin);
      }
      chat.append(title);
      chat.addEventListener("click", () => selectConversation(conversation.id));
      chat.addEventListener("contextmenu", event => {
        event.preventDefault();
        openConversationMenu(conversation.id, event.clientX, event.clientY);
      });
      chat.addEventListener("keydown", event => {
        if (event.key === "ContextMenu" || (event.shiftKey && event.key === "F10")) {
          event.preventDefault();
          const rect = chat.getBoundingClientRect();
          openConversationMenu(conversation.id, rect.left + 12, rect.bottom);
        }
      });
      list.append(chat);
    }
    group.append(list);
    els.projectList.append(group);
  }
  els.newChat.disabled = busy;
  els.addProject.disabled = busy;
}

function renderTopbar(data, config, busy) {
  const project = data.active_project || {};
  const hasProject = Boolean(data.active_project);
  els.projectName.textContent = project.name || "暂无项目";
  els.projectPath.textContent = project.workspace || "";
  els.conversationTime.textContent = data.active_conversation?.updated_at
    ? shortTime(data.active_conversation.updated_at)
    : "";

  if (els.modelSelect.options.length === 0) {
    for (const model of data.models || []) {
      const option = document.createElement("option");
      option.value = model.id;
      option.textContent = model.label || model.id;
      option.title = model.note || "";
      els.modelSelect.append(option);
    }
  }
  if (config.model && !Array.from(els.modelSelect.options).some((option) => option.value === config.model)) {
    const option = document.createElement("option");
    option.value = config.model;
    option.textContent = config.model;
    els.modelSelect.append(option);
  }
  if (!Array.from(els.modelSelect.options).some((option) => option.value === "__custom__")) {
    const custom = document.createElement("option");
    custom.value = "__custom__";
    custom.textContent = "自定义…";
    els.modelSelect.append(custom);
  }
  if (els.reasoningSelect.options.length === 0) {
    for (const level of data.reasoning_levels || []) {
      const option = document.createElement("option");
      option.value = level.id;
      option.textContent = level.label || level.id;
      option.title = level.note || "";
      els.reasoningSelect.append(option);
    }
  }

  ui.syncing = true;
  els.modelSelect.value = config.model || "deepseek-flash";
  els.reasoningSelect.value = config.reasoning_level || "medium";
  ui.syncing = false;

  els.modelSelect.disabled = busy;
  els.reasoningSelect.disabled = busy;
  els.send.disabled = busy || ui.pendingSend || ui.switchingMode || !hasProject;
  els.addAttachment.disabled = els.send.disabled || !data.active_conversation_id;
  const lesson = data.lesson || {};
  const protectedStep = data.agent_mode !== "do" && (lesson.pending_review || lesson.mode === "independent"
    || ["independent", "transfer"].includes(lesson.current_step?.kind));
  els.webSearch.disabled = els.addAttachment.disabled || Boolean(protectedStep);
  els.webSearch.parentElement.title = protectedStep ? "独立练习和作答审阅期间暂停联网搜索" : "";
  if (els.addAttachment.disabled && ui.mention) closeAttachmentPicker();
  els.message.disabled = !hasProject;
  els.cancel.disabled = !busy;
  els.saveSettings.disabled = busy;
  els.createProject.disabled = busy;
  els.submitAttempt.disabled = busy || ui.pendingSend || ui.switchingMode || !hasProject || Boolean(data.lesson?.pending_review);
  els.submitAttempt.hidden = data.agent_mode === "do" || !data.lesson?.current_step;

  const label = permissionLabel(config);
  els.permissionSummary.textContent = config.permission_mode === "full" ? "完全访问" : label;
  els.permissionsButton.classList.toggle("full-access", config.permission_mode === "full");
  els.permissionsButton.disabled = busy;
  if (busy) closePermissions();
  for (const option of els.permissionMenu.querySelectorAll("[data-permission-mode]")) {
    option.setAttribute("aria-checked", String(option.dataset.permissionMode === config.permission_mode));
    option.disabled = busy;
  }
  els.permissionMenuNote.hidden = config.permission_mode !== "custom";
  els.permissionMenuNote.textContent = els.permissionMenuNote.hidden ? "" : `当前配置：${label}`;

}

function renderConfigState(config) {
  if (!config) {
    els.apiStatus.textContent = "配置不可用";
    return;
  }
  if (!config.api_key_configured) {
    els.apiStatus.textContent = "API Key 未配置";
    els.apiStatus.className = "api-status";
  } else if (config.api_key_source === "config") {
    els.apiStatus.textContent = "API Key · 本地保存";
    els.apiStatus.className = "api-status ok";
  } else {
    els.apiStatus.textContent = "API Key · .env";
    els.apiStatus.className = "api-status ok";
  }
}

function renderStatus(data) {
  const status = data.status || "idle";
  const doing = data.agent_mode === "do";
  els.runStatus.textContent = !data.active_project ? "等待创建项目" : data.compacting ? "正在整理上下文" : doing && status === "running" ? "正在处理任务" : STATUS_LABELS[status] || status;
  els.runStatus.className = `run-status ${status}`;
  els.runStatus.hidden = !data.active_project || (status === "idle" && !data.compacting);
  els.message.placeholder = !data.active_project ? "请先创建或恢复项目，再开始对话。" : data.status === "waiting_approval"
    ? "请先处理上方的批准请求。"
    : doing ? "描述你希望完成的事。输入 @ 添加工作区文件…" : "写下你的思路或问题。输入 @ 添加工作区文件…";
}

function renderMode(data, busy) {
  const doing = data.agent_mode === "do";
  document.body.classList.toggle("doing-mode", doing);
  for (const [button, selected] of [[els.modeTeach, !doing], [els.modeDo, doing]]) {
    button.setAttribute("aria-pressed", String(selected));
    button.disabled = busy || ui.pendingSend || ui.switchingMode || !data.active_conversation_id;
    button.title = busy ? "先停止本轮处理或等待完成，再切换模式" : "";
  }
  els.teachingNavigation.hidden = doing;
  els.taskNavigation.hidden = !doing;
  els.toggleLesson.textContent = doing ? "任务进度" : "学习导航";
  els.welcomeTitle.textContent = doing ? "这次要完成什么？" : "今天想学会什么？";
  els.welcomeDescription.textContent = doing ? "告诉我你需要的结果和要求。" : "说说你的目标。我会拆成几个步骤，陪你动手练习。";
  els.teachWelcomeChips.hidden = doing;
  els.doWelcomeChips.hidden = !doing;
  els.send.firstChild.textContent = doing ? "发送 " : "提问 ";
  els.message.setAttribute("aria-label", doing ? "任务目标、要求或补充说明" : "学习目标、问题或你的尝试");
  els.retainedLearning.hidden = !(data.lesson?.steps?.length || data.lesson?.attempts?.length);
  els.retainedLearningNote.textContent = `共 ${data.lesson?.attempts?.length || 0} 次学习尝试，切回“带我学会”可继续。`;
  renderTask(data.task || {});
}

function renderTask(task) {
  const labels = {pending: "待开始", in_progress: "进行中", completed: "已完成", success: "成功", failed: "失败", error: "出错", denied: "受阻", cancelled: "已停止", blocked: "待处理", skipped: "已跳过", unknown: "待核实", not_started: "未启动"};
  const steps = Array.isArray(task.steps) ? task.steps : [];
  const acceptance = Array.isArray(task.acceptance) ? task.acceptance : [];
  const operations = Array.isArray(task.operations) ? task.operations : [];
  els.taskGoal.textContent = task.goal || "描述你希望完成的事，以及希望得到的结果。";
  const done = steps.filter(item => item.status === "completed").length;
  els.taskStatus.textContent = steps.length ? `计划进度 ${done} / ${steps.length}` : task.historical_plan ? "工作区已变更" : task.goal ? "目标已记录" : "等待任务";
  for (const [container, section, items, renderItem] of [
    [els.taskAcceptance, els.taskAcceptanceSection, acceptance, item => studyText("li", String(item))],
    [els.taskSteps, els.taskStepsSection, steps, item => {
      const row = studyText("li");
      const status = studyText("span", labels[item.status] || "待开始", "task-step-status");
      status.dataset.status = item.status;
      row.append(studyText("span", item.title || "步骤"), status);
      return row;
    }],
    [els.taskOperations, els.taskOperationsSection, operations.slice(-8), item => studyText("li",
      `${labels[item.status] || "待核实"} · ${item.name}${item.path ? ` · ${item.path}` : ""}${Number.isInteger(item.exit_code) ? ` · 退出码 ${item.exit_code}` : ""}${item.historical ? " · 原工作区" : ""}`)],
  ]) {
    container.replaceChildren(...items.map(renderItem));
    section.hidden = !items.length;
  }
  els.taskReportSection.hidden = !task.report;
  els.taskReport.textContent = task.report || "";
}

async function selectAgentMode(mode) {
  if (ui.switchingMode || ui.pendingSend || isBusy(ui.data?.status) || !ui.data?.active_conversation_id || mode === (ui.data.agent_mode || "teach")) return;
  const target = {mode, conversation_id: ui.data.active_conversation_id, mode_revision: ui.data.mode_revision ?? 0};
  ui.switchingMode = true;
  applyState(ui.data);
  try {
    const data = await api("/api/workspace/mode", {method: "POST", body: JSON.stringify(target)});
    applyState(data);
  } catch (error) { toast(error.message, true); }
  finally {
    ui.switchingMode = false;
    if (ui.data) applyState(ui.data);
  }
}

function renderLesson(lesson = {}, busy) {
  syncEvidenceDraft();
  const doing = ui.data?.agent_mode === "do";
  busy = busy || doing || ui.switchingMode;
  els.attemptEvidence.hidden = !ui.data?.active_project || doing;
  for (const element of [els.evidencePaths, els.attemptPrediction, els.attemptConfidence, els.attemptObservedResult, els.createPracticeCopy]) element.disabled = busy;
  els.viewPracticeDiff.disabled = !ui.data?.active_project;
  const recordedPrediction = lesson.pending_prediction?.step_id === lesson.current_step?.id ? lesson.pending_prediction : null;
  els.attemptPrediction.readOnly = Boolean(recordedPrediction);
  els.attemptConfidence.readOnly = Boolean(recordedPrediction);
  els.recordPrediction.disabled = busy || !lesson.current_step || Boolean(recordedPrediction) || lesson.pending_review;
  if (recordedPrediction) {
    els.attemptPrediction.value = recordedPrediction.text;
    els.attemptConfidence.value = recordedPrediction.confidence == null ? "" : String(recordedPrediction.confidence);
  }
  els.predictionStatus.textContent = recordedPrediction
    ? `已在 ${new Date(recordedPrediction.recorded_at).toLocaleString("zh-CN")} 记录，本步保留原预测`
    : "动手前记录后，可在提交时对照实际结果。";
  const key = JSON.stringify([lesson, busy, ui.reviewingAttempt, ui.data?.active_project_id || null, ui.data?.active_conversation_id || null]);
  if (key === ui.lastLessonKey) return;
  ui.lastLessonKey = key;
  const steps = lesson.steps || [];
  const step = lesson.current_step;
  const stepKey = `${ui.data?.active_conversation_id || ""}|${step?.id || ""}`;
  if (ui.lessonStepKey !== stepKey) { const panel = document.querySelector(".lesson-panel"); if (panel) panel.scrollTop = 0; ui.lessonStepKey = stepKey; }
  els.lessonEmpty.hidden = steps.length > 0;
  els.lessonEmpty.querySelector("strong").textContent = ui.data?.active_project ? "先定一个小目标" : "先创建一个项目";
  els.lessonEmpty.querySelector("p").textContent = ui.data?.active_project ? "发送学习目标后，这里会显示学习步骤和当前练习。" : "创建项目后，可以开始安排学习步骤。";

  els.lessonContent.hidden = !steps.length;
  els.lessonMode.textContent = lesson.mode === "independent" ? "独立尝试" : "引导学习";
  els.lessonGoal.textContent = lesson.goal || "";
  els.lessonProgressText.textContent = lesson.completed ? "本轮计划已完成" : `已走过 ${lesson.current || 0} / ${steps.length} 步`;
  els.lessonProgress.max = steps.length || 1;
  els.lessonProgress.value = lesson.current || 0;
  els.lessonSteps.replaceChildren();
  for (const [index, item] of steps.entries()) {
    const li = document.createElement("li");
    li.className = `${index === lesson.current ? "active" : ""} ${item.status}`;
    if (index === lesson.current) li.setAttribute("aria-current", "step");
    const number = document.createElement("span");
    number.className = "step-number";
    number.textContent = item.status === "skipped" ? "↷" : ["completed", "discussed"].includes(item.status) ? "✓" : String(index + 1);
    const copy = document.createElement("div");
    const title = document.createElement("strong");
    title.textContent = item.title;
    const label = document.createElement("span");
    const stepStatus = ({submitted: "待审阅", reviewed: "可继续", needs_revision: "待补充", completed: "已完成", discussed: "已讨论", skipped: "已跳过"})[item.status];
    label.textContent = [(lesson.kind_labels || {})[item.kind] || item.kind, stepStatus].filter(Boolean).join(" · ");
    copy.append(title, label);
    li.append(number, copy);
    els.lessonSteps.append(li);
  }
  els.currentStep.hidden = !step;
  if (step) {
    els.stepPosition.textContent = `当前第 ${(lesson.current || 0) + 1} / ${steps.length} 步`;
    els.stepTitle.textContent = step.title;
    markdown(els.stepTask, step.task);
    els.stepCriteria.textContent = step.success_criteria;
    els.assistanceNote.textContent = step.answer_viewed ? "本步已看过演示。" : step.hint_level ? `本步已使用 L${step.hint_level} 提示。` : "";
    els.nextStep.textContent = step.kind === "explain" ? "我理解了，继续" : "继续下一步";
  }
  for (const button of document.querySelectorAll("[data-learning-action]")) button.disabled = busy || !step;
  els.nextStep.disabled = busy || !lesson.can_continue;
  els.retryLearning.hidden = !lesson.can_retry;
  els.retryLearning.disabled = busy || !lesson.can_retry;
  els.reviewPendingAttempt.hidden = !lesson.pending_review;
  els.reviewPendingAttempt.disabled = busy || ui.reviewingAttempt;
  els.reviewPendingAttempt.textContent = busy || ui.reviewingAttempt ? "正在审阅，请稍候…" : "请导师审阅这次尝试";
  els.stepTransitionNote.dataset.state = lesson.pending_review ? "pending" : lesson.can_continue ? "ready" : "waiting";
  els.stepTransitionNote.textContent = lesson.pending_review
    ? "尝试已提交，等待审阅。"
    : lesson.can_continue ? "也可以在对话中输入“继续”。"
      : lesson.can_retry ? "本次检验尚未通过，可以重新练习。"
      : step?.status === "needs_revision" ? "请根据审阅反馈补充本次尝试。"
        : "先提交本步的尝试并完成审阅，再继续下一步。";
  const feedback = lesson.last_feedback;
  els.learningFeedback.hidden = !feedback;
  els.learningFeedback.replaceChildren();
  if (feedback) {
    const label = document.createElement("strong");
    let heading;
    if (feedback.practice?.correctness === "correct") {
      heading = lesson.can_continue && step?.status === "reviewed" ? "本次尝试审阅通过" : feedback.practice?.reasoning_quality !== "sound" ? "结果正确，仍需补充依据" : "结果正确，尚未满足本步标准";
    } else {
      heading = ({partially_correct: "部分完成，再试一小步", incorrect: "需要调整", uncertain: "证据不足，尚未验证"})[feedback.practice?.correctness] || "导师反馈";
    }
    label.textContent = lesson.pending_review ? `上次审阅：${heading}；新尝试待审阅` : heading;
    const body = document.createElement("p");
    body.textContent = feedback.feedback;
    const evidence = document.createElement("p");
    evidence.className = "feedback-evidence";
    evidence.textContent = `审阅依据：${feedback.evidence}`;
    els.learningFeedback.append(label, body, evidence);
    if (feedback.mastery_reason) {
      const note = document.createElement("p");
      note.textContent = feedback.mastery_reason;
      els.learningFeedback.append(note);
    }
  }
  els.lessonSummary.textContent = lesson.mastery_verified
    ? "本轮独立练习与迁移检验满足掌握规则。"
    : `已记录 ${lesson.attempts?.length || 0} 次尝试 · ${lesson.independent_successes || 0} 次独立通过`;
  renderEvidenceCards(lesson.evidence_cards || []);
  if (els.portfolioDialog.open && ui.portfolio) renderPortfolio(ui.portfolio);
}

function renderChat(data) {
  if (ui.historyConversationId !== data.active_conversation_id || ui.historyEpoch !== data.state_epoch) {
    ui.historyConversationId = data.active_conversation_id;
    ui.historyEpoch = data.state_epoch;
    ui.historyEvents.clear();
    ui.historyHasMore = null;
    ui.historyRequest = null;
  }
  if (ui.historyEvents.size) for (const event of data.events || []) ui.historyEvents.set(event.id, event);
  const mergedEvents = new Map(ui.historyEvents);
  for (const event of data.events || []) mergedEvents.set(event.id, event);
  const events = [...mergedEvents.values()].sort((a, b) => a.id - b.id);
  updateHistoryButton(data);
  const pendingId = data.pending?.id || "";
  const key = JSON.stringify([data.state_epoch, data.active_conversation_id, events, data.status, pendingId, data.active_question_id]);
  if (key === ui.lastChatKey) {
    updateChoiceControls(data);
    return;
  }
  ui.lastChatKey = key;
  const conversationKey = `${data.state_epoch}|${data.active_conversation_id}|`;
  const changedConversation = !ui.chatStructure.startsWith(conversationKey);
  const nearBottom = changedConversation || els.chatViewport.scrollHeight - els.chatViewport.scrollTop - els.chatViewport.clientHeight < 140;
  const previousScrollTop = els.chatViewport.scrollTop;
  if (changedConversation) ui.unread = false;
  else if (!nearBottom) ui.unread = true;
  const structure = `${conversationKey}${events.map(event => event.id).join(",")}`;
  if (structure === ui.chatStructure) {
    for (const event of events) {
      const previous = ui.renderedEvents.get(event.id);
      if (event.kind === "assistant" && JSON.stringify(previous) !== JSON.stringify(event)) {
        const node = els.messages.querySelector(`[data-event-id="${event.id}"]`);
        if (node) {
          markdown(node.querySelector(".markdown-body"), event.text);
          node.classList.toggle("streaming", Boolean(event.streaming));
          node.querySelector(".message-label").textContent = event.streaming ? "导师 · 正在输出" : event.interrupted ? "导师 · 回复已中断" : "导师";
        }
      }
    }
    ui.renderedEvents = new Map(events.map(event => [event.id, { ...event }]));
    updateChoiceControls(data);
    updateScrollPosition(nearBottom);
    return;
  }
  ui.chatStructure = structure;
  ui.renderedEvents = new Map(events.map(event => [event.id, { ...event }]));
  ui.toolCards.clear();
  ui.choiceCards.clear();
  ui.activeChoiceCard = null;
  els.messages.replaceChildren();
  els.welcome.hidden = !data.active_project || events.some((event) => ["user", "assistant", "choice_question"].includes(event.kind));

  const searchGroups = groupWebSearches(events);
  for (const event of events) {
    if (!event || !event.kind) continue;
    if (event.kind === "user") appendMessage("user", event.text, "你");
    else if (event.kind === "assistant") {
      const node = appendMessage("assistant", event.text, event.streaming ? "MTD 正在回复" : event.interrupted ? "MTD 回复已中断" : "MTD");
      node.dataset.eventId = event.id;
      node.classList.toggle("streaming", Boolean(event.streaming));
    }
    else if (event.kind === "choice_question") appendChoiceQuestion(event, data);
    else if (event.kind === "web_search") {
      const group = searchGroups.get(event.search_ref);
      if (!group || group.last === event) appendWebSearch(event, group);
    }
    else if (event.kind === "system") appendMessage("system", event.text);
    else if (event.kind === "error") appendMessage("error", event.text, "错误");
    else if (event.kind === "tool_start") appendToolStart(event);
    else if (event.kind === "tool_result") appendToolResult(event);
  }
  updateChoiceControls(data);
  if (!nearBottom) els.chatViewport.scrollTop = previousScrollTop;
  updateScrollPosition(nearBottom);
}

function appendChoiceQuestion(event, data) {
  const { active_conversation_id: conversationId, state_epoch: epoch } = data;
  const modeRevision = data.mode_revision ?? 0;
  const matchesDraft = draft => draft?.questionId === event.id && draft.epoch === epoch && draft.modeRevision === modeRevision;
  const saved = ui.choiceDrafts.get(conversationId);
  const draft = matchesDraft(saved) ? saved : {epoch, modeRevision, questionId: event.id, selected: null, text: ""};

  const form = document.createElement("form");
  form.className = "message choice-question";
  const group = document.createElement("fieldset");
  const list = document.createElement("div");
  list.className = "choice-options";
  group.append(studyText("legend", event.text, "choice-question-text"), list);

  function addOption(label, value) {
    const row = document.createElement("label");
    row.className = "choice-option";
    const radio = document.createElement("input");
    radio.type = "radio";
    radio.name = "answer";
    radio.value = String(value);
    radio.addEventListener("change", () => {
      draft.selected = value;
      ui.choiceDrafts.set(conversationId, draft);
      updateChoiceControls(ui.data);
    });
    row.append(radio, studyText("span", label));
    list.append(row);
    return row;
  }

  (event.options || []).forEach(addOption);
  const otherRow = addOption("其他", "other");
  const field = document.createElement("label");
  field.className = "choice-other-field";
  const textarea = document.createElement("textarea");
  textarea.rows = 2;
  textarea.maxLength = 20000;
  textarea.required = true;
  textarea.value = draft.text;
  field.append(studyText("span", "写下你的回答"), textarea);
  const submit = studyText("button", "提交答案", "choice-submit");
  submit.type = "submit";

  function update(active, locked) {
    const showOther = active && draft.selected === "other";
    if (active !== (form.dataset.active === "true")) {
      if (active && draft.selected !== null) {
        list.querySelector(`input[value="${draft.selected}"]`).checked = true;
      } else {
        const checked = list.querySelector("input:checked");
        if (checked) checked.checked = false;
      }
    }
    form.dataset.active = String(active);
    group.disabled = !active || locked;
    otherRow.hidden = !active;
    field.hidden = !showOther;
    textarea.disabled = !showOther || locked;
    submit.hidden = !active;
    submit.disabled = group.disabled || draft.selected === null || (showOther && !draft.text.trim());
  }

  textarea.addEventListener("input", () => {
    draft.text = textarea.value;
    updateChoiceControls(ui.data);
  });
  form.addEventListener("submit", async submission => {
    submission.preventDefault();
    const sameConversation = () => ui.data?.active_conversation_id === conversationId && ui.data.state_epoch === epoch && (ui.data.mode_revision ?? 0) === modeRevision;
    if (submit.disabled || !sameConversation() || ui.data.active_question_id !== event.id) return;
    const answer = draft.selected === "other" ? {other: draft.text.trim()} : {option_index: draft.selected};
    const sent = await submitComposer("/api/workspace/chat/choice", {question_id: event.id, mode_revision: modeRevision, ...answer}, {preserveDraft: true});
    if (sent && matchesDraft(ui.choiceDrafts.get(conversationId))) ui.choiceDrafts.delete(conversationId);
    if (!sameConversation() || document.activeElement !== document.body) return;
    if (sent) els.message.focus({preventScroll: true});
    else if (submit.isConnected && !submit.disabled) submit.focus({preventScroll: true});
  });

  form.append(group, field, submit);
  update(false, true);
  ui.choiceCards.set(event.id, {update});
  els.messages.append(form);
}

function updateChoiceControls(data) {
  const choice = ui.choiceCards.get(data.active_question_id);
  if (choice !== ui.activeChoiceCard) ui.activeChoiceCard?.update(false, true);
  ui.activeChoiceCard = choice;
  choice?.update(true, ui.pendingSend || ui.switchingMode || isBusy(data.status));
}

function appendMessage(kind, text, label) {
  const node = document.createElement("div");
  node.className = `message ${kind}`;
  if (label) {
    const meta = document.createElement("span");
    meta.className = "message-label";
    meta.textContent = label;
    node.append(meta);
  }
  const body = document.createElement("div");
  body.className = kind === "assistant" ? "markdown-body" : "message-text";
  if (kind === "assistant") markdown(body, text);
  else {
    body.textContent = text;
    if (kind === "user" && (String(text).length > 1000 || String(text).split("\n").length > 12)) scrollRegion(body, "你的消息，可滚动查看完整内容");
  }
  node.append(body);
  els.messages.append(node);
  return node;
}

function groupWebSearches(events) {
  const groups = new Map();
  for (const event of events) {
    if (event.kind !== "web_search" || !event.search_ref) continue;
    const group = groups.get(event.search_ref) || {queries: new Set(), sources: []};
    group.last = event;
    if (event.query) group.queries.add(event.query);
    if (event.sources?.length) group.sources = event.sources;
    groups.set(event.search_ref, group);
  }
  return groups;
}

function appendWebSearch(event, group) {
  const card = studyText("div", "", "web-search-result");
  card.append(studyText("p", event.text));
  const queries = group ? [...group.queries] : event.query ? [event.query] : [];
  if (queries.length) card.append(studyText("p", `搜索词：${queries.join(" / ")}`, "web-search-queries"));
  const list = document.createElement("ol");
  const sources = group?.sources || event.sources;
  for (const [index, source] of (Array.isArray(sources) ? sources : []).entries()) {
    let url;
    try { url = new URL(source?.url); } catch { continue; }
    if (!["http:", "https:"].includes(url.protocol) || url.username || url.password) continue;
    const row = document.createElement("li");
    row.value = index + 1;
    const link = studyText("a", source.title || url.hostname);
    link.href = url.href;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    const sourceInfo = source.date ? `${url.hostname} · 发布于 ${source.date}` : url.hostname;
    row.append(link, studyText("small", sourceInfo));
    list.append(row);
  }
  if (list.children.length) card.append(list);
  els.messages.append(card);
}

function toolLabel(name) {
  return ({ plan_learning: "安排学习步骤", review_learning_attempt: "审阅你的尝试", record_learning_help: "记录教学帮助", read_file: "查看本地文件", write_file: "演示文件修改", run_command: "执行本机命令", list_dir: "查看目录", grep: "搜索相关内容" })[name] || name || "工具";
}

function copyTextButton(label, value) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "tool-copy";
  button.textContent = label;
  button.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(value); button.textContent = "已复制"; }
    catch { toast("无法访问剪贴板，请选择下方文本手动复制。", true); }
  });
  return button;
}

function appendToolStart(event) {
  const card = document.createElement("div");
  card.className = "tool-card";
  const head = document.createElement("div");
  head.className = "tool-card-head";
  const name = document.createElement("span");
  name.className = "tool-name";
  name.textContent = toolLabel(event.tool);
  const badge = document.createElement("span");
  badge.className = "tool-badge";
  badge.textContent = "进行中";
  head.append(name, badge);
  const detail = document.createElement("details");
  const summary = document.createElement("summary");
  summary.textContent = "查看操作详情";
  detail.append(summary);
  const key = event.call_id || event.tool;
  detail.open = ui.toolDetails.has(key);
  detail.addEventListener("toggle", () => {
    if (!detail.isConnected) return;
    if (detail.open) ui.toolDetails.add(key); else ui.toolDetails.delete(key);
  });
  const args = scrollRegion(document.createElement("pre"), "操作参数，可滚动查看");
  args.textContent = pretty(event.arguments || {});
  detail.append(args);
  if (event.tool === "run_command" && event.arguments?.command) detail.append(copyTextButton("复制命令", event.arguments.command));
  card.append(head, detail);
  els.messages.append(card);
  const item = { card, badge, detail, args: event.arguments || {} };
  ui.toolCards.set(key, item);
  return item;
}

function toolOutcome(parsed) {
  const error = String(parsed.error || "");
  if (parsed.cancelled || /^(?:操作|执行|本次执行)已取消/.test(error)) return {kind: "cancelled", label: "已停止", summary: "这次操作已停止，已保留收到的输出。"};
  if (parsed.timed_out) return {kind: "timeout", label: "执行超时", summary: "命令在限定时间内没有结束。下方保留了已收到的输出。"};
  if (parsed.ok === false && (parsed.denied || /^(?:用户(?:拒绝|没有授予)|当前没有可用的批准通道)/.test(error))) return {kind: "denied", label: "未获批准", summary: error};
  if (parsed.ok === false || (typeof parsed.returncode === "number" && parsed.returncode !== 0)) {
    const detail = error || String(parsed.stderr || "").trim().split(/\r?\n/)[0];
    return {kind: "failed", label: typeof parsed.returncode === "number" ? `退出码 ${parsed.returncode}` : "操作失败", summary: detail || "命令未成功结束，也没有返回错误文本。请检查命令与运行环境。"};
  }
  return {kind: "success", label: "已完成", summary: ""};
}

function appendToolResult(event) {
  const key = event.call_id || event.tool;
  const item = ui.toolCards.get(key) || appendToolStart({...event, arguments: {}});
  let parsed = {};
  try { parsed = typeof event.result === "string" ? JSON.parse(event.result) : event.result || {}; } catch { /* legacy plain result */ }
  if (!parsed || typeof parsed !== "object") parsed = {};
  const outcome = toolOutcome(parsed);
  item.badge.textContent = outcome.label;
  item.card.classList.toggle("failed", !["success", "cancelled"].includes(outcome.kind));
  item.card.dataset.outcome = outcome.kind;
  const duration = typeof parsed.duration_ms === "number" ? `用时 ${(parsed.duration_ms / 1000).toFixed(1)} 秒` : "";
  const meta = [parsed.shell, duration].filter(Boolean).join(" · ");
  if (meta) { const node = document.createElement("div"); node.className = "tool-result-meta"; node.textContent = meta; item.card.insertBefore(node, item.detail); }
  const explanation = outcome.kind === "success" ? "" : typeof parsed.summary === "string" ? parsed.summary : typeof parsed.diagnostic === "string" ? parsed.diagnostic : outcome.summary;
  if (explanation) { const node = document.createElement("p"); node.className = "tool-result-summary"; node.textContent = explanation.slice(0, 600); item.card.insertBefore(node, item.detail); }
  let hint = typeof parsed.hint === "string" ? parsed.hint : "";
  if (!hint && /Python was not found|不是内部或外部命令|not recognized|command not found/i.test(String(parsed.stderr || ""))) hint = "命令未被识别。打开“设置与权限”查看实际使用的命令行和 Python 路径。";
  if (hint) { const node = document.createElement("p"); node.className = "tool-result-hint"; node.textContent = hint; item.card.insertBefore(node, item.detail); }
  const hasStreams = "stdout" in parsed || "stderr" in parsed;
  if (hasStreams) {
    for (const [field, label] of [["stdout", "标准输出"], ["stderr", "错误输出"]]) {
      const value = String(parsed[field] || "");
      if (!value.trim()) continue;
      const heading = document.createElement("div"); heading.className = "tool-output-heading"; heading.textContent = label;
      heading.append(copyTextButton("复制", value));
      const output = scrollRegion(document.createElement("pre"), `${label}，可滚动查看`); output.textContent = value;
      item.detail.append(heading, output);
    }
    if (!String(parsed.stdout || "").trim() && !String(parsed.stderr || "").trim()) {
      const empty = document.createElement("p"); empty.className = "tool-result-meta"; empty.textContent = "此命令没有产生文本输出。"; item.detail.append(empty);
    }
  } else {
    const output = scrollRegion(document.createElement("pre"), "操作结果，可滚动查看"); output.textContent = pretty(event.result || ""); item.detail.append(output);
  }
  if (event.tool === "run_command" && parsed.command && !item.args.command) item.detail.append(copyTextButton("复制命令", parsed.command));
  if (hasStreams) {
    const raw = document.createElement("details");
    const rawSummary = document.createElement("summary"); rawSummary.textContent = "原始结果";
    const rawText = scrollRegion(document.createElement("pre"), "原始结果，可滚动查看"); rawText.textContent = pretty(event.result || "");
    raw.append(rawSummary, rawText); item.detail.append(raw);
  }
  ui.toolCards.delete(key);
}

function renderApproval(pending) {
  els.approval.hidden = !pending;
  if (!pending) return;
  const args = pending.arguments || {};
  const labels = { run_command: "执行本机命令", write_file: "写入文件", read_file: "读取文件", list_dir: "查看文件夹", grep: "搜索文件内容" };
  els.approvalTool.textContent = labels[pending.tool] || pending.tool || "执行操作";
  els.approvalContext.textContent = pending.tool === "run_command"
    ? `执行目录：${args.resolved_path || (args.cwd && args.cwd !== "." ? args.cwd : ui.data?.active_project?.workspace) || "."}`
    : `文件位置：${args.resolved_path || args.path || "."}`;
  els.approvalArgs.textContent = pending.tool === "run_command" ? args.command || ""
    : pending.tool === "write_file" ? args.content || "（空文件）" : args.pattern || args.resolved_path || args.path || ".";
  els.approvalRaw.textContent = pretty(args);
  els.approvalReason.textContent = args.outside_workspace
    ? "此操作将访问工作区以外的路径，需要你批准。"
    : ui.data?.config?.permission_mode === "auto"
      ? "这项操作未能自动确认为内置只读检查，需要你批准。"
      : "当前模式需要你确认这次操作。";
}

function permissionLabel(config = {}) {
  if (config.permission_mode === "custom") return config.allow_write || config.allow_shell ? "自定义权限" : "仅查看";
  return ({request: "请求批准", auto: "帮我批准", full: "完全访问权限"})[config.permission_mode] || "请求批准";
}

function closePermissions() {
  els.permissionMenu.hidden = true;
  els.permissionsButton.setAttribute("aria-expanded", "false");
}

function togglePermissions() {
  const open = els.permissionMenu.hidden;
  els.permissionMenu.hidden = !open;
  els.permissionsButton.setAttribute("aria-expanded", String(open));
  if (open) (els.permissionMenu.querySelector('[aria-checked="true"]') || els.permissionMenu.querySelector('[role="menuitemradio"]')).focus();
}

async function selectPermissionMode(mode) {
  closePermissions();
  try {
    const data = await api("/api/workspace/config", {method: "POST", body: JSON.stringify({permission_mode: mode})});
    applyState(data);
    toast(`已切换为${permissionLabel(data.config)}。`);
  } catch (error) { toast(error.message, true); }
}

/* ---------- actions ---------- */

function closeProjectMenu(restoreFocus = false) {
  const id = ui.contextProjectId;
  els.projectMenu.hidden = true;
  ui.contextProjectId = null;
  for (const row of els.projectList.querySelectorAll(".project-item")) {
    row.classList.remove("context-target");
    if (restoreFocus && row.dataset.projectId === id) row.focus();
  }
}
function openProjectMenu(id, x, y) {
  if (isBusy(ui.data?.status)) { toast("导师正在运行，请先停止或等待完成后再管理项目。", true); return; }
  closePermissions(); closeConversationMenu(); closeProjectMenu();
  const project = ui.data?.projects?.find(item => item.id === id);
  if (!project) return;
  ui.contextProjectId = id;
  els.pinProjectLabel.textContent = project.pinned ? "取消置顶" : "置顶";
  for (const row of els.projectList.querySelectorAll(".project-item")) row.classList.toggle("context-target", row.dataset.projectId === id);
  els.projectMenu.hidden = false;
  const rect = els.projectMenu.getBoundingClientRect();
  els.projectMenu.style.left = `${Math.max(8, Math.min(x, window.innerWidth - rect.width - 8))}px`;
  els.projectMenu.style.top = `${Math.max(8, Math.min(y, window.innerHeight - rect.height - 8))}px`;
  els.renameProjectMenu.focus();
}
function contextProject() { return ui.data?.projects?.find(item => item.id === ui.contextProjectId); }
async function editProject(id, action, value, success) {
  try {
    const data = await api("/api/workspace/edit-project", {method: "POST", body: JSON.stringify({id, action, value})});
    applyState(data);
    if (success) toast(success);
    return true;
  } catch (error) { toast(error.message, true); return false; }
}

function closeConversationMenu(restoreFocus = false) {
  const id = ui.contextConversationId;
  els.conversationMenu.hidden = true;
  ui.contextConversationId = null;
  for (const row of els.projectList.querySelectorAll("[data-conversation-id]")) {
    row.classList.remove("context-target");
    if (restoreFocus && row.dataset.conversationId === id) row.focus();
  }
}

function openConversationMenu(id, x, y) {
  if (isBusy(ui.data?.status)) { toast("导师正在运行，请先停止或等待完成后再管理对话。", true); return; }
  closePermissions();
  closeProjectMenu();
  closeConversationMenu();
  ui.contextConversationId = id;
  const conversation = ui.data?.conversations?.find(item => item.id === id);
  if (!conversation) return;
  els.pinConversationLabel.textContent = conversation.pinned ? "取消置顶" : "置顶";
  els.moveConversationMenu.disabled = (ui.data?.projects?.length || 0) < 2;
  for (const row of els.projectList.querySelectorAll("[data-conversation-id]")) {
    row.classList.toggle("context-target", row.dataset.conversationId === id);
  }
  els.conversationMenu.hidden = false;
  const rect = els.conversationMenu.getBoundingClientRect();
  els.conversationMenu.style.left = `${Math.max(8, Math.min(x, window.innerWidth - rect.width - 8))}px`;
  els.conversationMenu.style.top = `${Math.max(8, Math.min(y, window.innerHeight - rect.height - 8))}px`;
  els.renameConversationMenu.focus();
}

function contextConversation() {
  return ui.data?.conversations?.find(item => item.id === ui.contextConversationId);
}

async function editConversation(id, action, value, success) {
  try {
    const data = await api("/api/workspace/edit-conversation", {method: "POST", body: JSON.stringify({id, action, value})});
    applyState(data);
    if (success) toast(success);
    return true;
  } catch (error) { toast(error.message, true); return false; }
}

function requestRenameConversation() {
  const conversation = contextConversation();
  closeConversationMenu();
  if (!conversation) return;
  ui.editingConversationId = conversation.id;
  els.renameConversationInput.value = conversation.title || "";
  els.renameConversationDialog.showModal();
  els.renameConversationInput.focus();
  els.renameConversationInput.select();
}

async function confirmRenameConversation() {
  const title = els.renameConversationInput.value.trim();
  if (!title) { toast("请输入对话名称。", true); els.renameConversationInput.focus(); return; }
  els.confirmRenameConversation.disabled = true;
  const ok = await editConversation(ui.editingConversationId, "rename", title, "对话已重命名。");
  if (ok) els.renameConversationDialog.close();
  els.confirmRenameConversation.disabled = false;
}

function requestMoveConversation() {
  const conversation = contextConversation();
  closeConversationMenu();
  if (!conversation) return;
  ui.editingConversationId = conversation.id;
  els.moveConversationSelect.replaceChildren();
  for (const project of ui.data.projects.filter(item => item.id !== conversation.project_id)) {
    const option = document.createElement("option");
    option.value = project.id;
    option.textContent = project.name;
    option.title = project.workspace;
    els.moveConversationSelect.append(option);
  }
  if (!els.moveConversationSelect.options.length) { toast("请先添加其他项目。", true); return; }
  els.moveConversationDialog.showModal();
  els.moveConversationSelect.focus();
}

async function confirmMoveConversation() {
  const projectId = els.moveConversationSelect.value;
  els.confirmMoveConversation.disabled = true;
  const ok = await editConversation(ui.editingConversationId, "move", projectId, "对话已移至目标项目。");
  if (ok) { ui.expanded.set(projectId, true); ui.sidebarKey = ""; renderSidebar(ui.data, isBusy(ui.data.status)); els.moveConversationDialog.close(); }
  els.confirmMoveConversation.disabled = false;
}

function renderArchived(data, busy) {
  const archived = data.archived_conversations || [];
  const projects = data.archived_projects || [];
  const count = archived.length + projects.length;
  els.archivedCount.textContent = count ? String(count) : "";
  els.openArchived.disabled = busy;
  if (!els.archivedDialog.open) return;
  els.archivedList.replaceChildren();
  if (!count) {
    const empty = document.createElement("p");
    empty.className = "dialog-note";
    empty.textContent = "还没有归档的项目或对话。";
    els.archivedList.append(empty);
  }
  for (const project of projects) {
    const row = document.createElement("div"); row.className = "archived-conversation";
    const copy = document.createElement("div"); const title = document.createElement("strong"); title.textContent = project.name;
    const note = document.createElement("span"); note.textContent = `项目 · ${project.total_conversation_count} 段对话`;
    copy.append(title, note);
    const restore = document.createElement("button"); restore.type = "button"; restore.className = "button"; restore.textContent = "恢复"; restore.disabled = busy;
    restore.setAttribute("aria-label", `恢复项目 ${project.name}`);
    restore.addEventListener("click", () => editProject(project.id, "archive", false, "项目已恢复。"));
    row.append(copy, restore); els.archivedList.append(row);
  }
  for (const conversation of archived) {
    const row = document.createElement("div");
    row.className = "archived-conversation";
    const copy = document.createElement("div");
    const title = document.createElement("strong");
    title.textContent = conversation.title || "新对话";
    const project = document.createElement("span");
    project.textContent = data.projects.find(item => item.id === conversation.project_id)?.name || "项目";
    copy.append(title, project);
    const restore = document.createElement("button");
    restore.type = "button";
    restore.className = "button";
    restore.textContent = "恢复";
    restore.disabled = busy;
    restore.setAttribute("aria-label", `恢复 ${conversation.title || "新对话"}`);
    restore.addEventListener("click", () => editConversation(conversation.id, "archive", false, "对话已恢复。"));
    row.append(copy, restore);
    els.archivedList.append(row);
  }
}

function requestDeleteConversation() {
  const conversation = ui.data?.conversations?.find(item => item.id === ui.contextConversationId);
  closeConversationMenu();
  if (!conversation) return;
  ui.deleteConversationId = conversation.id;
  els.deleteConversationName.textContent = conversation.title || "新对话";
  els.deleteConversationDialog.showModal();
  // The cancel action gets initial focus to avoid deleting through a stray Enter.
  els.deleteConversationDialog.querySelector('.dialog-actions [value="cancel"]').focus();
}

async function deleteConversation() {
  const id = ui.deleteConversationId;
  if (!id || ui.deleting) return;
  ui.deleting = true;
  els.confirmDeleteConversation.disabled = true;
  try {
    const data = await api("/api/workspace/delete-conversation", {method: "POST", body: JSON.stringify({id})});
    els.deleteConversationDialog.close();
    applyState(data);
    toast("对话已删除。");
    els.message.focus();
  } catch (error) { toast(error.message, true); }
  finally { ui.deleting = false; els.confirmDeleteConversation.disabled = isBusy(ui.data?.status); }
}

function evidenceFormValues() {
  return {paths: els.evidencePaths.value, prediction: els.attemptPrediction.value,
    confidence: els.attemptConfidence.value, observed_result: els.attemptObservedResult.value};
}

function syncEvidenceDraft() {
  const conversationId = ui.data?.active_conversation_id;
  const stepKey = `${conversationId || ""}|${ui.data?.lesson?.current_step?.id || ""}`;
  if (ui.evidenceStepKey === stepKey) return;
  if (ui.evidenceStepKey) ui.evidenceDrafts.set(ui.evidenceStepKey, evidenceFormValues());
  const draft = ui.evidenceDrafts.get(stepKey) || {};
  els.evidencePaths.value = draft.paths || "";
  els.attemptPrediction.value = draft.prediction || "";
  els.attemptConfidence.value = draft.confidence || "";
  els.attemptObservedResult.value = draft.observed_result || "";
  ui.evidenceConversationId = conversationId;
  ui.evidenceStepKey = stepKey;
  els.attemptEvidence.open = false;
  ui.practiceContext = null;
  if (els.practiceDialog.open) els.practiceDialog.close();
}

function selectedEvidencePaths() {
  const paths = els.evidencePaths.value.split(/\r?\n/).map(value => value.trim()).filter(Boolean);
  if (paths.length > 3) throw new Error("每次最多附上 3 个作品文件。");
  if (paths.some(path => /^(?:[/\\]|[A-Za-z]:)/.test(path) || path.split(/[/\\]/).includes(".."))) {
    throw new Error("请填写工作区内的相对文件路径。");
  }
  return [...new Set(paths)];
}

function attemptEvidencePayload() {
  const payload = {paths: selectedEvidencePaths()};
  const prediction = els.attemptPrediction.value.trim();
  const observed = els.attemptObservedResult.value.trim();
  const rawConfidence = els.attemptConfidence.value.trim();
  const recorded = ui.data?.lesson?.pending_prediction?.step_id === ui.data?.lesson?.current_step?.id && ui.data?.lesson?.pending_prediction;
  if (prediction && !recorded) payload.prediction = prediction;
  if (observed) payload.observed_result = observed;
  if (rawConfidence && !recorded) {
    const confidence = Number(rawConfidence);
    if (!Number.isInteger(confidence) || confidence < 0 || confidence > 100) throw new Error("信心程度请填写 0 到 100 的整数。");
    payload.confidence = confidence;
  }
  return payload;
}

async function recordPrediction() {
  if (isBusy(ui.data?.status) || !ui.data?.lesson?.current_step || ui.data.lesson.pending_prediction) return;
  try {
    const payload = attemptEvidencePayload();
    if (!payload.prediction) throw new Error("先写下你预计会出现的结果。");
    els.recordPrediction.disabled = true;
    const data = await api("/api/workspace/learning/prediction", {method: "POST", body: JSON.stringify({
      prediction: payload.prediction, confidence: payload.confidence,
      conversation_id: ui.data.active_conversation_id, mode_revision: ui.data.mode_revision,
    })});
    applyState(data);
  } catch (error) { toast(error.message, true); }
  finally { els.recordPrediction.disabled = isBusy(ui.data?.status) || Boolean(ui.data?.lesson?.pending_prediction) || !ui.data?.lesson?.current_step; }
}

function studyText(tag, text, className = "") {
  const element = document.createElement(tag);
  element.textContent = text || "";
  element.className = className;
  return element;
}

function renderEvidenceCards(cards) {
  els.evidenceCards.hidden = !cards.length;
  els.evidenceCards.replaceChildren();
  if (!cards.length) return;
  els.evidenceCards.append(studyText("h3", "作品与尝试证据"));
  for (const card of [...cards].reverse()) {
    const details = document.createElement("details");
    details.className = "evidence-card";
    const status = card.mastery_passed ? "迁移检验通过" : card.practice?.correctness === "correct" ? "已审阅" : "待改进";
    details.append(studyText("summary", `${card.task || "学习尝试"} · ${status}`));
    const practice = card.practice || {};
    details.append(studyText("p", practice.answer_viewed ? "本次保留演示帮助记录" : practice.hint_level ? `本次使用 L${practice.hint_level} 提示` : "本次未记录提示或演示", "evidence-meta"));
    if (card.explanation) details.append(studyText("p", `我的思路 · ${card.explanation}`));
    if (card.prediction) details.append(studyText("p", `${card.prediction_recorded_at ? "预先记录预测" : "提交时的预测"} · ${card.prediction}${card.confidence != null ? `（信心 ${card.confidence}%）` : ""}`));
    if (card.observed_result) details.append(studyText("p", `实际观察 · ${card.observed_result}`));
    for (const artifact of card.artifacts || []) {
      const file = studyText("div", "", "artifact-evidence");
      file.append(studyText("strong", artifact.path));
      const fingerprint = artifact.hash || artifact.sha256 || "";
      file.append(studyText("p", `${artifact.size ?? 0} 字节 · 指纹 ${fingerprint.slice(0, 12)}`, "evidence-meta"));
      for (const check of artifact.checks || []) file.append(studyText("p", `${check.passed ? "✓" : "需检查"} ${check.name || check.type}${check.detail ? ` · ${check.detail}` : ""}`, check.passed ? "check-passed" : "check-failed"));
      details.append(file);
    }
    if (card.feedback) details.append(studyText("p", `导师反馈 · ${card.feedback}`));
    if (card.evidence) details.append(studyText("p", `审阅依据 · ${card.evidence}`, "evidence-meta"));
    els.evidenceCards.append(details);
  }
}

function updateHistoryButton(data) {
  const hasMore = ui.historyHasMore ?? data.history_has_more ?? (data.events || []).length >= 500;
  els.loadHistory.hidden = !data.active_conversation_id || !hasMore;
  els.loadHistory.disabled = Boolean(ui.historyRequest);
  els.loadHistory.textContent = ui.historyRequest ? "正在加载更早记录…" : "加载更早的学习记录";
}

async function loadEarlierHistory() {
  const conversationId = ui.data?.active_conversation_id;
  if (!conversationId || ui.historyRequest) return;
  const events = [...ui.historyEvents.values(), ...(ui.data.events || [])];
  if (!events.length) return;
  const before = Math.min(...events.map(event => event.id));
  const request = {conversationId, epoch: ui.data.state_epoch};
  ui.historyRequest = request;
  updateHistoryButton(ui.data);
  try {
    const query = new URLSearchParams({conversation_id: conversationId, before, limit: 100});
    const history = await api(`/api/workspace/history?${query}`);
    if (history.conversation_id !== conversationId || ui.data?.active_conversation_id !== conversationId || ui.data.state_epoch !== request.epoch || ui.historyRequest !== request) return;
    const height = els.chatViewport.scrollHeight;
    const top = els.chatViewport.scrollTop;
    for (const event of history.events || []) ui.historyEvents.set(event.id, event);
    ui.historyHasMore = history.has_more;
    renderChat(ui.data);
    els.chatViewport.scrollTop = top + els.chatViewport.scrollHeight - height;
  } catch (error) { toast(error.message, true); }
  finally {
    if (ui.historyRequest === request) ui.historyRequest = null;
    updateHistoryButton(ui.data || {});
  }
}

function renderPortfolio(data) {
  const skills = data.skills || [];
  const dueCount = (data.due_challenges || []).length;
  els.portfolioSummary.textContent = `${skills.length} 项学习能力 · ${data.artifact_count || 0} 份作品证据 · ${dueCount} 项到期挑战`;
  els.openPortfolio.querySelector("span:last-child").textContent = dueCount ? `能力证据册 · ${dueCount} 项待复验` : "我的能力证据册";
  els.portfolioList.replaceChildren();
  if (!skills.length) els.portfolioList.append(studyText("p", "完成一次学习尝试后，你的作品和反馈会汇集在这里。", "dialog-note"));
  for (const skill of skills) {
    const card = studyText("section", "", "portfolio-skill");
    card.append(studyText("h3", skill.goal));
    const status = skill.delayed_verified ? "隔日迁移已验证" : skill.mastery_verified ? "当次迁移已通过" : "正在积累独立证据";
    card.append(studyText("p", `${status} · ${skill.attempt_count || 0} 次尝试 · ${skill.independent_successes || 0} 次独立通过`, "evidence-meta"));
    if (skill.last_verified_at) card.append(studyText("p", `最近验证 ${new Date(skill.last_verified_at).toLocaleDateString("zh-CN")}${skill.due_at ? ` · 下次复验 ${new Date(skill.due_at).toLocaleDateString("zh-CN")}` : ""}`, "evidence-meta"));
    for (const artifact of skill.artifacts || []) card.append(studyText("p", `◇ ${artifact.path} · ${(artifact.hash || artifact.sha256 || "").slice(0, 12)}`, "portfolio-artifact"));
    if (skill.last_feedback?.feedback) card.append(studyText("p", skill.last_feedback.feedback));
    if ((data.due_challenges || []).some(item => item.skill_id === skill.skill_id)) {
      const button = studyText("button", "开始新的独立挑战", "button primary");
      button.type = "button";
      button.disabled = isBusy(ui.data?.status) || ui.challengeLoading;
      button.addEventListener("click", () => startSkillChallenge(skill.skill_id));
      card.append(button);
    }
    els.portfolioList.append(card);
  }
  els.exportPortfolio.disabled = !skills.length;
}

async function refreshPortfolio(silent = false) {
  if (ui.portfolioLoading) return;
  ui.portfolioLoading = true;
  els.refreshPortfolio.disabled = true;
  try {
    ui.portfolio = await api("/api/workspace/portfolio");
    renderPortfolio(ui.portfolio);
  } catch (error) {
    els.portfolioSummary.textContent = "暂时无法读取能力记录，请稍后刷新。";
    if (!silent) toast(error.message, true);
  } finally {
    ui.portfolioLoading = false;
    els.refreshPortfolio.disabled = false;
  }
}

async function startSkillChallenge(skillId) {
  if (ui.challengeLoading || isBusy(ui.data?.status)) return;
  ui.challengeLoading = true;
  renderPortfolio(ui.portfolio || {});
  try {
    const data = await api("/api/workspace/learning/challenge", {method: "POST", body: JSON.stringify({skill_id: skillId})});
    els.portfolioDialog.close();
    applyState(data);
    els.message.focus();
  } catch (error) { toast(error.message, true); }
  finally { ui.challengeLoading = false; if (ui.portfolio) renderPortfolio(ui.portfolio); }
}

function portfolioMarkdown(data) {
  const lines = ["# 我的学习成果", "", `导出日期 ${new Date().toLocaleDateString("zh-CN")}`, ""];
  for (const skill of data.skills || []) {
    lines.push(`## ${skill.goal}`, "", `尝试 ${skill.attempt_count || 0} 次，独立通过 ${skill.independent_successes || 0} 次。`,
      skill.delayed_verified ? "隔日迁移已验证。" : skill.mastery_verified ? "当次迁移已通过。" : "正在积累独立证据。", "");
    if (skill.last_verified_at) lines.push(`最近验证 ${skill.last_verified_at}`, "");
    for (const artifact of skill.artifacts || []) lines.push(`- 作品 ${artifact.path}，SHA-256 ${artifact.hash || artifact.sha256 || ""}`);
    if (skill.last_feedback?.feedback) lines.push("", `导师反馈 ${skill.last_feedback.feedback}`);
    lines.push("");
  }
  return lines.join("\n");
}

function exportPortfolio() {
  if (!ui.portfolio?.skills?.length) return;
  const text = portfolioMarkdown(ui.portfolio);
  els.portfolioExport.value = text;
  els.portfolioExport.hidden = false;
  const url = URL.createObjectURL(new Blob([text], {type: "text/markdown;charset=utf-8"}));
  const link = document.createElement("a");
  link.href = url;
  link.download = "我的学习成果.md";
  link.click();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  els.portfolioExport.focus();
  els.portfolioExport.select();
}

async function createPracticeCopy() {
  if (ui.practiceLoading || isBusy(ui.data?.status) || !ui.data?.active_project) return;
  try {
    const paths = selectedEvidencePaths();
    if (!paths.length) throw new Error("先在作品文件中填写要练习的文本文件路径。");
    ui.practiceLoading = true;
    els.createPracticeCopy.disabled = true;
    const data = await api("/api/workspace/practice-copy", {method: "POST", body: JSON.stringify({paths, conversation_id: ui.data.active_conversation_id, mode_revision: ui.data.mode_revision})});
    applyState(data);
    toast("练习副本已创建，可以在新项目中尝试和对照修改。");
  } catch (error) { toast(error.message, true); }
  finally { ui.practiceLoading = false; els.createPracticeCopy.disabled = isBusy(ui.data?.status); }
}

async function openPracticeDiff() {
  if (!ui.data?.active_project) return;
  const context = {conversationId: ui.data.active_conversation_id, epoch: ui.data.state_epoch, modeRevision: ui.data.mode_revision};
  ui.practiceContext = context;
  els.practiceSummary.textContent = "正在读取副本差异…";
  els.practiceDiffs.replaceChildren();
  els.resetPractice.disabled = true;
  els.practiceDialog.showModal();
  try {
    const data = await api(`/api/workspace/practice-copy?conversation_id=${encodeURIComponent(context.conversationId)}`);
    if (ui.practiceContext !== context || ui.data?.active_conversation_id !== context.conversationId || ui.data.state_epoch !== context.epoch) return;
    els.practiceSummary.textContent = data.available ? "这里显示练习副本相对创建时的文件变化。" : "当前项目还没有练习副本。可用选定的作品文件创建副本。";
    els.resetPractice.disabled = !data.available || isBusy(ui.data?.status);
    for (const item of data.diffs || []) {
      const block = document.createElement("details");
      block.open = true;
      block.append(studyText("summary", item.path));
      block.append(scrollRegion(studyText("pre", item.diff || "此文件与起点一致。"), "文件差异，可滚动查看"));
      els.practiceDiffs.append(block);
    }
  } catch (error) { els.practiceSummary.textContent = error.message; }
}

async function resetPracticeCopy() {
  const context = ui.practiceContext;
  if (!context || ui.practiceLoading || isBusy(ui.data?.status) || ui.data?.active_conversation_id !== context.conversationId || ui.data.state_epoch !== context.epoch || ui.data.mode_revision !== context.modeRevision) return;
  if (!window.confirm("将还原练习副本中的这些文件，副本内的修改会被覆盖。确认还原？")) return;
  ui.practiceLoading = true;
  els.resetPractice.disabled = true;
  try {
    const data = await api("/api/workspace/practice-reset", {method: "POST", body: JSON.stringify({conversation_id: context.conversationId, mode_revision: context.modeRevision})});
    applyState(data);
    els.practiceDialog.close();
    toast("练习副本已还原，可以重新亲手尝试。");
  } catch (error) { toast(error.message, true); }
  finally { ui.practiceLoading = false; }
}

async function refresh() {
  if (ui.polling) return;
  ui.polling = true;
  try {
    const data = await api("/api/workspace/state");
    applyState(data);
    setConnection(ui.streamConnected ? "online" : "connecting", ui.streamConnected ? "已连接" : "实时连接恢复中");
  } catch (error) {
    setConnection("offline", "连接中断");
    els.connectionStatus.title = error.message;
  } finally {
    ui.polling = false;
  }
}

async function learningAction(action) {
  try {
    const data = await api("/api/workspace/learning/action", { method: "POST", body: JSON.stringify({ action, conversation_id: ui.data?.active_conversation_id, mode_revision: ui.data?.mode_revision }) });
    applyState(data);
  } catch (error) { toast(error.message, true); }
}

async function submitAttempt() {
  const answer = els.message.value.trim();
  if (!answer) { toast("先写下你的思路、操作或观察到的结果。", true); els.message.focus(); return; }
  try {
    const evidence = attemptEvidencePayload();
    const draftKey = composerDraftKey();
    const attachments = ui.attachmentDrafts.get(draftKey);
    if (attachments?.length) {
      if (attachments.some(file => !file.path)) {
        throw new Error("本机附件仅用于聊天。请移除后用 @ 选择工作区文件，再提交作品。");
      }
      evidence.paths = [...new Set([...evidence.paths, ...attachments.map(file => file.path)])];
      if (evidence.paths.length > 3) throw new Error("作品与附件合计最多 3 个文件，请移除多余文件。");
      if (!window.confirm("将以下工作区文件作为作品提交并保存快照，确认提交吗？\n\n" + evidence.paths.join("\n"))) return;
    }
    if (evidence.paths.length) evidence.expected_workspace = ui.data.active_project.workspace;
    const conversationId = ui.data?.active_conversation_id;
    const draft = evidenceFormValues();
    const sent = await submitComposer("/api/workspace/learning/attempt", {answer, ...evidence});
    if (sent && attachments?.length) clearSentAttachments(draftKey, attachments);
    if (sent && conversationId === ui.data?.active_conversation_id && JSON.stringify(evidenceFormValues()) === JSON.stringify(draft)) {
      const recorded = ui.data?.lesson?.pending_prediction;
      const fields = recorded ? [els.evidencePaths, els.attemptObservedResult] : [els.evidencePaths, els.attemptPrediction, els.attemptConfidence, els.attemptObservedResult];
      for (const element of fields) element.value = "";
    }
    if (sent && draftKey === composerDraftKey()) ui.queueDraft?.(true);
  } catch (error) { toast(error.message, true); }
}

async function selectProject(projectId) {
  try {
    const data = await api("/api/workspace/select-project", {
      method: "POST",
      body: JSON.stringify({ id: projectId }),
    });
    applyState(data);
  } catch (error) {
    toast(error.message, true);
  }
}

async function selectConversation(conversationId) {
  try {
    const data = await api("/api/workspace/select-conversation", {
      method: "POST",
      body: JSON.stringify({ id: conversationId }),
    });
    applyState(data);
    if (document.body.classList.contains("sidebar-open")) {
      setCompactPanel(els.toggleSidebar, false);
      els.toggleSidebar.focus();
    }
  } catch (error) {
    toast(error.message, true);
  }
}

async function newConversation(projectId = null) {
  if (!projectId && !ui.data?.active_project) { openProjectDialog(); return; }
  try {
    const data = await api("/api/workspace/conversation", {
      method: "POST",
      body: JSON.stringify({ project_id: projectId }),
    });
    ui.expanded.set(data.active_project_id, true);
    applyState(data);
    setCompactPanel(els.toggleSidebar, false);
    els.message.focus();
  } catch (error) {
    toast(error.message, true);
  }
}

function renderAttachments() {
  const draftKey = composerDraftKey();
  const files = ui.attachmentDrafts.get(draftKey) || [];
  els.attachmentChips.hidden = !files.length;
  els.attachmentChips.replaceChildren(...files.map((file, index) => {
    const name = file.path || file.name;
    const chip = studyText("span", "", "attachment-chip");
    const label = studyText("span", name);
    label.title = name;
    const remove = studyText("button", "×");
    remove.type = "button";
    remove.setAttribute("aria-label", `移除附件 ${name}`);
    remove.addEventListener("click", () => {
      ui.attachmentDrafts.set(draftKey, files.filter((_, i) => i !== index));
      renderAttachments();
      ui.queueDraft?.();
      els.message.focus();
    });
    chip.append(label, remove);
    return chip;
  }));
}

function addAttachments(files) {
  const draftKey = composerDraftKey();
  if (!draftKey) return false;
  const draft = [...(ui.attachmentDrafts.get(draftKey) || [])];
  for (const file of files) {
    if (file.path && draft.some(item => item.path === file.path)) continue;
    draft.push(file);
  }
  if (draft.length > 3) {
    toast("每条消息最多添加 3 个文本文件。", true);
    return false;
  }
  ui.attachmentDrafts.set(draftKey, draft);
  renderAttachments();
  ui.queueDraft?.();
  return true;
}

async function readLocalAttachments() {
  const files = [...els.attachmentInput.files];
  els.attachmentInput.value = "";
  const target = ui.filePickerTarget;
  ui.filePickerTarget = null;
  const current = () => target && !ui.switchingMode && target.draftKey === composerDraftKey()
    && target.workspace === ui.data?.active_project?.workspace
    && target.modeRevision === (ui.data?.mode_revision ?? 0);
  if (!files.length || !current()) return;
  if (files.length + (ui.attachmentDrafts.get(target.draftKey)?.length || 0) > 3) {
    toast("每条消息最多添加 3 个文本文件。", true);
    return;
  }
  try {
    const attachments = await Promise.all(files.map(async file => {
      if (file.size > 80000) throw new Error(`${file.name} 超过单个附件的大小限制。`);
      let content;
      try { content = new TextDecoder("utf-8", {fatal: true}).decode(await file.arrayBuffer()); }
      catch { throw new Error(`无法读取 ${file.name}，请选择 UTF-8 文本文件。`); }
      if (content.includes("\0") || /\.pdf$/i.test(file.name)) throw new Error(`${file.name} 不是受支持的 UTF-8 文本文件。`);
      if ([...content].length > 20000) throw new Error(`${file.name} 超过 20,000 个字符。`);
      return {name: file.name, content};
    }));
    if (current()) addAttachments(attachments);
  } catch (error) {
    if (current()) toast(error.message, true);
  }
}

function closeAttachmentPicker() {
  clearTimeout(ui.mention?.timer);
  ui.mention = null;
  els.attachmentPicker.hidden = true;
}

function updateAttachmentPicker() {
  closeAttachmentPicker();
  const {value, selectionStart, selectionEnd} = els.message;
  if (ui.composing || els.addAttachment.disabled || selectionStart !== selectionEnd) return;
  // Avoid triggering inside email addresses, and allow the full-width ＠.
  const match = value.slice(0, selectionStart).match(/(?:^|[^A-Za-z0-9_.%+-])([@＠]([^\s@＠]*))$/u);
  const conversationId = ui.data?.active_conversation_id;
  if (!match || !conversationId) return;
  const start = selectionStart - match[1].length;
  const end = selectionStart;
  const mention = {start, end, value};
  ui.mention = mention;
  els.attachmentStatus.textContent = "正在查找工作区文件…";
  els.attachmentResults.replaceChildren();
  els.attachmentPicker.hidden = false;
  mention.timer = setTimeout(async () => {
    try {
      const query = new URLSearchParams({q: match[2].slice(0, 300), conversation_id: conversationId});
      const {paths} = await api(`/api/workspace/attachment-paths?${query}`);
      if (ui.mention !== mention) return;
      els.attachmentStatus.textContent = paths.length ? "工作区文件 · ↑↓ 选择，Enter 添加" : "没有找到匹配的工作区文件。";
      for (const path of paths) {
        const option = studyText("button", "", "attachment-option");
        option.type = "button";
        option.title = path;
        option.setAttribute("aria-label", path);
        const split = path.lastIndexOf("/");
        const name = studyText("span", path.slice(split + 1), "attachment-file-name");
        option.append(name);
        if (split >= 0) option.append(studyText("small", path.slice(0, split), "attachment-file-path"));
        option.addEventListener("click", () => {
          if (ui.mention !== mention || els.message.value !== value || !addAttachments([{path}])) return;
          els.message.setRangeText("", start, end, "end");
          ui.queueDraft?.();
          closeAttachmentPicker();
          resizeComposer();
          els.message.focus();
        });
        els.attachmentResults.append(option);
      }
    } catch (error) {
      if (ui.mention === mention) els.attachmentStatus.textContent = error.message;
    }
  }, 150);
}

function attachmentPickerKey(event) {
  if (!ui.mention) return false;
  const options = [...els.attachmentResults.children];
  if (event.key === "Escape") {
    closeAttachmentPicker();
    els.message.focus();
  } else if (options.length && (event.key === "ArrowDown" || event.key === "ArrowUp")) {
    const current = options.indexOf(document.activeElement);
    const next = current < 0 ? (event.key === "ArrowDown" ? 0 : options.length - 1)
      : (current + (event.key === "ArrowDown" ? 1 : -1) + options.length) % options.length;
    options[next].focus();
  } else if (event.key === "Enter" && !event.shiftKey && event.target === els.message) {
    options[0]?.click();
  } else {
    return false;
  }
  event.preventDefault();
  return true;
}

async function sendMessage(event) {
  event.preventDefault();
  const text = els.message.value.trim();
  const draftKey = composerDraftKey();
  const attachments = ui.attachmentDrafts.get(draftKey);
  const search = els.webSearch.checked && !els.webSearch.disabled;
  if (search && !text) {
    toast("请输入本轮要讨论的问题。", true);
    return;
  }
  if (!text && !attachments?.length) return;
  const payload = {message: text || "请概述这些附件的内容。"};
  if (search) payload.web_search = true;
  if (attachments?.length) {
    payload.attachments = attachments;
    if (ui.data.active_project?.workspace) payload.expected_workspace = ui.data.active_project.workspace;
  }
  const sent = await submitComposer("/api/workspace/chat", payload);
  if (sent && attachments?.length) clearSentAttachments(draftKey, attachments);
  if (sent && draftKey === composerDraftKey()) ui.queueDraft?.(true);
}

function clearSentAttachments(draftKey, attachments) {
  const remaining = (ui.attachmentDrafts.get(draftKey) || []).filter(file => !attachments.includes(file));
  if (remaining.length) ui.attachmentDrafts.set(draftKey, remaining);
  else ui.attachmentDrafts.delete(draftKey);
  if (draftKey === composerDraftKey()) renderAttachments();
  ui.queueDraft?.();
}

async function submitComposer(path, payload, {preserveDraft = false} = {}) {
  if (ui.pendingSend || ui.switchingMode || isBusy(ui.data?.status) || ui.composing || !ui.data?.active_project) return;
  const sentDraft = els.message.value;
  const conversationId = ui.data?.active_conversation_id;
  const modeRevision = ui.data?.mode_revision ?? 0;
  const draftKey = composerDraftKey();
  ui.pendingSend = true;
  els.send.disabled = true;
  els.addAttachment.disabled = true;
  els.webSearch.disabled = true;
  if (ui.mention) closeAttachmentPicker();
  els.submitAttempt.disabled = true;
  if (ui.data?.active_question_id != null) updateChoiceControls(ui.data);
  try {
    const data = await api(path, {
      method: "POST",
      body: JSON.stringify({mode_revision: modeRevision, ...payload, conversation_id: conversationId}),
    });
    if (!preserveDraft) {
      ui.filesToReselect?.delete(draftKey);
      // A new draft may have been typed while the request was in flight.
      if (ui.data?.active_conversation_id === conversationId && (ui.data.mode_revision ?? 0) === modeRevision && els.message.value === sentDraft) els.message.value = "";
      else if (ui.drafts.get(draftKey) === sentDraft) ui.drafts.delete(draftKey);
      resizeComposer();
    }
    applyState(data);
    updateScrollPosition(true);
    return true;
  } catch (error) {
    toast(error.message, true);
    return false;
  } finally {
    ui.pendingSend = false;
    if (ui.data) applyState(ui.data);
  }
}

async function approve(allow) {
  const pending = ui.data?.pending;
  if (!pending) return;
  try {
    const data = await api("/api/workspace/approve", {
      method: "POST",
      body: JSON.stringify({ id: pending.id, allow }),
    });
    applyState(data);
  } catch (error) {
    toast(error.message, true);
  }
}

async function cancelRun() {
  const conversationId = ui.data?.active_conversation_id;
  const runId = ui.data?.run_id;
  if (!conversationId || !runId) return;
  try {
    const data = await api("/api/workspace/cancel", {
      method: "POST", body: JSON.stringify({conversation_id: conversationId, run_id: runId}),
    });
    applyState(data);
  } catch (error) {
    toast(error.message, true);
  }
}

async function saveTopbarConfig() {
  if (ui.syncing) return;
  let model = els.modelSelect.value;
  if (model === "__custom__") {
    const entered = window.prompt("输入模型名", ui.data?.config?.model || "");
    if (!entered || !entered.trim()) {
      await refresh();
      return;
    }
    model = entered.trim();
    if (!Array.from(els.modelSelect.options).some((option) => option.value === model)) {
      const option = document.createElement("option");
      option.value = model;
      option.textContent = model;
      els.modelSelect.append(option);
    }
    els.modelSelect.value = model;
  }
  try {
    const data = await api("/api/workspace/config", {
      method: "POST",
      body: JSON.stringify({
        model,
        reasoning_level: els.reasoningSelect.value,
      }),
    });
    applyState(data);
    toast("模型与推理强度已更新。");
  } catch (error) {
    toast(error.message, true);
    await refresh();
  }
}

/* ---------- settings dialog ---------- */

const connectionHint = els.connectionResult.textContent;
let connectionRevision = 0;

function resetConnectionResult() {
  connectionRevision++;
  els.connectionResult.className = "dialog-note";
  els.connectionResult.textContent = connectionHint;
}

async function testConnection() {
  const revision = ++connectionRevision;
  els.testConnection.disabled = true;
  els.connectionResult.className = "dialog-note";
  els.connectionResult.textContent = "正在测试当前模型…";
  try {
    const result = await api("/api/workspace/test-connection", {
      method: "POST",
      body: JSON.stringify({api_key: els.settingsApiKey.value, base_url: els.settingsBaseUrl.value,
        clear_api_key: els.settingClearKey.checked}),
    });
    if (revision !== connectionRevision) return;
    els.connectionResult.className = "dialog-note " + (result.ok ? "success" : "error");
    els.connectionResult.textContent = result.ok
      ? `连接成功 · ${result.model} · ${result.elapsed_ms} ms` : result.message;
  } catch (error) {
    if (revision !== connectionRevision) return;
    els.connectionResult.className = "dialog-note error";
    els.connectionResult.textContent = error.message;
  } finally {
    els.testConnection.disabled = false;
  }
}

function showUpdateStatus(status) {
  $("#current-version").textContent = "当前版本 v" + status.current;
  els.autoUpdates.checked = status.auto;
  els.updateResult.className = status.ok ? "dialog-note" : "dialog-note error";
  const checked = status.last_check ? "上次检查 " + new Date(status.last_check).toLocaleString("zh-CN") : "";
  els.updateResult.textContent = status.message || checked;
}

async function checkUpdates(automatic) {
  const bridge = window.pywebview?.api;
  if (!bridge?.check_updates || els.checkUpdates.disabled) return;
  els.checkUpdates.disabled = true;
  try {
    if (automatic) {
      showUpdateStatus(await bridge.update_status());
      els.updateSection.hidden = false;
    }
    els.updateResult.textContent = "正在检查 GitHub 发行版…";
    const result = await bridge.check_updates(automatic);
    els.updateSection.hidden = false;
    showUpdateStatus(result);
    if (!result.ok) return;
    els.releasePreview.hidden = els.updateBadge.hidden = !result.available;
    if (result.available) {
      els.releasePreview.dataset.version = result.version;
      $("#release-version").textContent = "发现新版本 v" + result.version;
      $("#release-notes").textContent = result.notes || "请到 GitHub 查看本次更新内容。";
      if (automatic) toast("发现新版本 v" + result.version + "，请在「设置与权限」中查看。");
    }
  } catch {
    els.updateSection.hidden = false;
    els.updateResult.textContent = "暂时无法检查更新，请稍后重试。";
  } finally {
    els.checkUpdates.disabled = false;
  }
}

async function configureUpdates(skip) {
  els.autoUpdates.disabled = true;
  const auto = els.autoUpdates.checked;
  try {
    const result = await window.pywebview.api.configure_updates(skip ? null : auto,
      skip ? els.releasePreview.dataset.version : null);
    showUpdateStatus(result);
    if (skip && result.ok) {
      els.releasePreview.hidden = els.updateBadge.hidden = true;
      els.updateResult.textContent = "已跳过 v" + result.skipped + "，仍可手动检查。";
    }
  } catch {
    if (!skip) els.autoUpdates.checked = !auto;
    els.updateResult.textContent = "无法保存更新设置。";
  } finally {
    els.autoUpdates.disabled = false;
  }
}

function openSettings() {
  const data = ui.data;
  if (!data) return;
  const config = data.config || {};
  els.settingsApiKey.value = "";
  els.settingsApiKey.placeholder = config.api_key_configured
    ? "已配置，留空保持不变"
    : "输入 DeepSeek API Key";
  els.settingsBaseUrl.value = config.base_url || "";
  els.settingsContextWindow.value = config.context_window ?? 96000;
  els.settingsWorkspace.textContent = data.active_project?.workspace || "未选择";
  els.settingClearKey.checked = false;
  resetConnectionResult();
  els.settingsPermissionSummary.textContent = `操作权限：${permissionLabel(config)}。在输入框下方的权限菜单中切换。`;
  els.settingsDialog.showModal();
}

async function saveSettings() {
  els.saveSettings.disabled = true;
  try {
    const data = await api("/api/workspace/config", {
      method: "POST",
      body: JSON.stringify({
        api_key: els.settingsApiKey.value,
        clear_api_key: els.settingClearKey.checked,
        base_url: els.settingsBaseUrl.value,
        context_window: Number(els.settingsContextWindow.value),
      }),
    });
    els.settingsDialog.close();
    applyState(data);
    toast("设置已保存。");
  } catch (error) {
    toast(error.message, true);
  } finally {
    els.saveSettings.disabled = false;
  }
}

function openProjectDialog(project = null) {
  const relocating = Boolean(project?.id);
  ui.relocatingProjectId = relocating ? project.id : null;
  els.projectDialogTitle.textContent = relocating ? "重新选择工作区文件夹" : "新建项目";
  els.createProject.textContent = relocating ? "保存路径" : "创建项目";
  els.projectNameInput.readOnly = relocating;
  els.projectNameInput.value = relocating ? project.name : "";
  els.projectWorkspaceInput.value = relocating ? project.workspace : "";
  els.projectDialog.showModal();
  els.projectNameInput.focus();
}

async function chooseWorkspace() {
  if (!window.pywebview?.api?.choose_workspace) {
    toast("请在桌面版中选择文件夹；浏览器中可粘贴文件夹完整路径。", true);
    return;
  }
  els.chooseWorkspace.disabled = true;
  try {
    const selected = await window.pywebview.api.choose_workspace(els.projectWorkspaceInput.value.trim() || "");
    if (selected) {
      els.projectWorkspaceInput.value = selected;
      if (!els.projectNameInput.value.trim()) els.projectNameInput.value = selected.replace(/[\\/]+$/, "").split(/[\\/]/).pop() || "项目";
    }
  } catch (error) { toast(error.message || "无法打开文件夹选择器，请重试。", true); }
  finally { els.chooseWorkspace.disabled = false; }
}

function applySessionPatch(patch) {
  if (!ui.data || patch.state_epoch !== ui.data.state_epoch || patch.active_conversation_id !== ui.data.active_conversation_id || patch.version < ui.data.version) return;
  const events = new Map(ui.data.events.map(item => [item.id, item]));
  for (const item of patch.events) events.set(item.id, item);
  applyState({ ...ui.data, ...patch, events: [...events.values()].sort((a, b) => a.id - b.id).slice(-500) });
}

function connectEvents() {
  if (!window.EventSource) { setConnection("connecting", "轮询连接"); ui.pollTimer = window.setInterval(refresh, 3000); return; }
  const source = new EventSource("/api/workspace/events");
  ui.eventSource = source;
  source.addEventListener("state", event => applyState(JSON.parse(event.data)));
  source.addEventListener("session", event => applySessionPatch(JSON.parse(event.data)));
  source.onopen = () => { ui.streamConnected = true; setConnection("online", "已连接"); clearInterval(ui.pollTimer); ui.pollTimer = null; };
  source.onerror = () => {
    ui.streamConnected = false;
    setConnection("connecting", "重连中");
    if (!ui.pollTimer) ui.pollTimer = window.setInterval(refresh, 3000);
  };
}

async function createProject() {
  if (!els.projectWorkspaceInput.value.trim()) {
    toast("请先选择工作区文件夹，或填写完整路径。", true);
    els.projectWorkspaceInput.focus();
    return;
  }
  els.createProject.disabled = true;
  try {
    const relocating = ui.relocatingProjectId;
    const data = await api(relocating ? "/api/workspace/edit-project" : "/api/workspace/project", {
      method: "POST",
      body: JSON.stringify(relocating ? {id: relocating, action: "workspace", value: els.projectWorkspaceInput.value} : {
        name: els.projectNameInput.value,
        workspace: els.projectWorkspaceInput.value,
      }),
    });
    els.projectDialog.close();
    applyState(data);
    toast(relocating ? "工作区路径已更新，聊天和学习记录已保留。" : "项目已创建。");
  } catch (error) {
    toast(error.message, true);
  } finally {
    els.createProject.disabled = false;
  }
}

/* ---------- bind ---------- */

els.renameProjectMenu.addEventListener("click", () => { const item = contextProject(); closeProjectMenu(); if (!item) return; ui.editingProjectId = item.id; els.renameProjectInput.value = item.name; els.renameProjectDialog.showModal(); els.renameProjectInput.focus(); els.renameProjectInput.select(); });
async function confirmRenameProject() {
  const name = els.renameProjectInput.value.trim(); if (!name) { toast("请输入项目名称。", true); return; }
  els.confirmRenameProject.disabled = true;
  if (await editProject(ui.editingProjectId, "rename", name, "项目已重命名。")) els.renameProjectDialog.close();
  els.confirmRenameProject.disabled = isBusy(ui.data?.status);
}
els.confirmRenameProject.addEventListener("click", confirmRenameProject);
els.renameProjectInput.addEventListener("keydown", event => { if (event.key === "Enter") { event.preventDefault(); confirmRenameProject(); } });
els.relocateProjectMenu.addEventListener("click", () => { const item = contextProject(); closeProjectMenu(); if (item) openProjectDialog(item); });
els.pinProjectMenu.addEventListener("click", () => { const item = contextProject(); closeProjectMenu(); if (item) editProject(item.id, "pin", !item.pinned, item.pinned ? "已取消项目置顶。" : "项目已置顶。"); });
els.archiveProjectMenu.addEventListener("click", () => { const item = contextProject(); closeProjectMenu(); if (item) editProject(item.id, "archive", true, (ui.data.projects.length === 1 ? "项目已归档，当前暂无项目；" : "项目已归档，") + "可在左下角恢复。"); });
els.deleteProjectMenu.addEventListener("click", () => {
  const item = contextProject(); closeProjectMenu(); if (!item) return;
  ui.deleteProjectId = item.id; els.deleteProjectName.textContent = item.name;
  els.deleteProjectNote.textContent = `将删除此项目的 ${item.total_conversation_count} 段对话及其学习记录，删除后无法恢复。工作区文件会保留。${ui.data.projects.length === 1 ? "删除后将显示“暂无项目”，可随时重新创建。" : ""}`;
  els.deleteProjectDialog.showModal(); els.deleteProjectDialog.querySelector('.dialog-actions [value="cancel"]').focus();
});
els.confirmDeleteProject.addEventListener("click", async () => {
  const id = ui.deleteProjectId; if (!id || ui.deletingProject) return; ui.deletingProject = true; els.confirmDeleteProject.disabled = true;
  const ok = await editProject(id, "delete", null, "项目及其对话已删除，工作区文件已保留。");
  if (ok) els.deleteProjectDialog.close(); ui.deletingProject = false; els.confirmDeleteProject.disabled = isBusy(ui.data?.status);
});
els.deleteProjectDialog.addEventListener("close", () => { ui.deleteProjectId = null; });
els.projectMenu.addEventListener("keydown", event => {
  if (event.key === "Escape") { event.preventDefault(); closeProjectMenu(true); }
  else if (["ArrowDown", "ArrowUp", "Home", "End"].includes(event.key)) { event.preventDefault(); const items = [...els.projectMenu.querySelectorAll('[role="menuitem"]')]; const index = items.indexOf(document.activeElement); const next = event.key === "Home" ? 0 : event.key === "End" ? items.length - 1 : (index + (event.key === "ArrowDown" ? 1 : -1) + items.length) % items.length; items[next].focus(); }
});
document.addEventListener("click", event => { if (!event.target.closest("#project-context-menu")) closeProjectMenu(); });
document.addEventListener("scroll", () => closeProjectMenu(), true);
window.addEventListener("resize", () => closeProjectMenu());

els.chatForm.addEventListener("submit", sendMessage);
els.deleteConversationMenu.addEventListener("click", requestDeleteConversation);
els.renameConversationMenu.addEventListener("click", requestRenameConversation);
els.pinConversationMenu.addEventListener("click", () => { const item = contextConversation(); closeConversationMenu(); if (item) editConversation(item.id, "pin", !item.pinned, item.pinned ? "已取消置顶。" : "对话已置顶。"); });
els.archiveConversationMenu.addEventListener("click", () => { const item = contextConversation(); closeConversationMenu(); if (item) editConversation(item.id, "archive", true, "对话已归档，可在左下角恢复。"); });
els.moveConversationMenu.addEventListener("click", requestMoveConversation);
els.confirmRenameConversation.addEventListener("click", confirmRenameConversation);
els.confirmMoveConversation.addEventListener("click", confirmMoveConversation);
els.renameConversationInput.addEventListener("keydown", event => { if (event.key === "Enter") { event.preventDefault(); confirmRenameConversation(); } });
els.openArchived.addEventListener("click", () => { els.archivedDialog.showModal(); renderArchived(ui.data, isBusy(ui.data.status)); });
els.closeArchived.addEventListener("click", () => els.archivedDialog.close());
els.confirmDeleteConversation.addEventListener("click", deleteConversation);
els.deleteConversationDialog.addEventListener("close", () => { ui.deleteConversationId = null; });
els.conversationMenu.addEventListener("keydown", event => {
  if (event.key === "Escape") { event.preventDefault(); closeConversationMenu(true); }
  else if (["ArrowDown", "ArrowUp", "Home", "End"].includes(event.key)) {
    event.preventDefault();
    const items = [...els.conversationMenu.querySelectorAll('[role="menuitem"]:not(:disabled)')];
    const index = items.indexOf(document.activeElement);
    const next = event.key === "Home" ? 0 : event.key === "End" ? items.length - 1 : (index + (event.key === "ArrowDown" ? 1 : -1) + items.length) % items.length;
    items[next].focus();
  }
});
document.addEventListener("click", event => { if (!event.target.closest("#conversation-context-menu")) closeConversationMenu(); });
document.addEventListener("scroll", () => closeConversationMenu(), true);
window.addEventListener("resize", () => closeConversationMenu());
els.message.addEventListener("keydown", (event) => {
  if (event.isComposing || ui.composing || event.keyCode === 229) return;
  if (attachmentPickerKey(event)) return;
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    els.chatForm.requestSubmit();
  }
});
els.message.addEventListener("compositionstart", () => { ui.composing = true; closeAttachmentPicker(); });
els.message.addEventListener("compositionend", () => { ui.composing = false; resizeComposer(); updateAttachmentPicker(); });
els.message.addEventListener("input", () => { resizeComposer(); updateAttachmentPicker(); });
for (const field of [els.message, els.evidencePaths, els.attemptPrediction, els.attemptConfidence, els.attemptObservedResult]) {
  field.addEventListener("input", queueDraft);
  field.addEventListener("blur", flushDraft);
}
window.addEventListener("pagehide", flushDraft);
document.addEventListener("visibilitychange", () => { if (document.hidden) flushDraft(); });
els.message.addEventListener("click", updateAttachmentPicker);
els.message.addEventListener("keyup", event => {
  if (["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) updateAttachmentPicker();
});
els.attachmentResults.addEventListener("keydown", attachmentPickerKey);
els.addAttachment.addEventListener("click", () => {
  ui.filePickerTarget = {draftKey: composerDraftKey(), modeRevision: ui.data?.mode_revision ?? 0, workspace: ui.data?.active_project?.workspace};
  els.attachmentInput.click();
});
els.attachmentInput.addEventListener("change", readLocalAttachments);
for (const type of ["pointerdown", "focusin"]) {
  document.addEventListener(type, event => {
    if (event.target !== els.message && !els.attachmentPicker.contains(event.target)) closeAttachmentPicker();
  });
}
els.chatViewport.addEventListener("scroll", () => updateScrollPosition(), {passive: true});
els.jumpLatest.addEventListener("click", () => { updateScrollPosition(true); els.message.focus(); });
els.newChat.addEventListener("click", () => newConversation());
els.chooseWorkspace.addEventListener("click", chooseWorkspace);
function setCompactPanel(toggle, open) {
  const className = toggle === els.toggleSidebar ? "sidebar-open" : "lesson-open";
  document.body.classList.toggle(className, open);
  toggle.setAttribute("aria-expanded", String(open));
}

const compactPanels = [
  [els.toggleSidebar, "(max-width: 760px)"],
  [els.toggleLesson, "(max-width: 1120px)"],
];
for (const [toggle, breakpoint] of compactPanels) {
  const panel = document.getElementById(toggle.getAttribute("aria-controls"));
  const isOpen = () => toggle.getAttribute("aria-expanded") === "true";
  toggle.addEventListener("click", () => {
    const open = !isOpen();
    for (const [other] of compactPanels) setCompactPanel(other, other === toggle && open);
    if (open) panel.focus({preventScroll: true});
  });
  window.matchMedia(breakpoint).addEventListener("change", () => setCompactPanel(toggle, false));
  document.addEventListener("pointerdown", event => {
    if (isOpen() && !panel.contains(event.target) && !toggle.contains(event.target)
        && !event.target.closest("dialog, [role=menu]")) setCompactPanel(toggle, false);
  });
  window.addEventListener("keydown", event => {
    if (event.key !== "Escape" || !isOpen() || event.defaultPrevented || document.querySelector("dialog[open]")) return;
    setCompactPanel(toggle, false);
    toggle.focus();
    event.preventDefault();
  });
}
els.addProject.addEventListener("click", openProjectDialog);
els.createFirstProject.addEventListener("click", openProjectDialog);
els.openSettings.addEventListener("click", openSettings);
els.permissionsButton.addEventListener("click", togglePermissions);
for (const option of els.permissionMenu.querySelectorAll("[data-permission-mode]")) {
  option.addEventListener("click", () => selectPermissionMode(option.dataset.permissionMode));
}
document.addEventListener("click", event => { if (!event.target.closest(".permission-control")) closePermissions(); });
els.permissionMenu.addEventListener("keydown", event => {
  const options = [...els.permissionMenu.querySelectorAll('[role="menuitemradio"]')];
  const index = options.indexOf(document.activeElement);
  if (event.key === "Escape") { closePermissions(); els.permissionsButton.focus(); event.preventDefault(); }
  else if (["ArrowDown", "ArrowUp", "Home", "End"].includes(event.key)) {
    event.preventDefault();
    const next = event.key === "Home" ? 0 : event.key === "End" ? options.length - 1
      : (index + (event.key === "ArrowDown" ? 1 : -1) + options.length) % options.length;
    options[next].focus();
  }
});
els.saveSettings.addEventListener("click", saveSettings);
els.testConnection.addEventListener("click", testConnection);
for (const field of [els.settingsApiKey, els.settingsBaseUrl, els.settingClearKey]) {
  field.addEventListener("input", resetConnectionResult);
}
els.settingsDialog.addEventListener("close", () => { els.settingsApiKey.value = ""; resetConnectionResult(); });
els.checkUpdates.addEventListener("click", () => checkUpdates(false));
els.autoUpdates.addEventListener("change", () => configureUpdates(false));
$("#skip-release").addEventListener("click", () => configureUpdates(true));
$("#open-release").addEventListener("click", async () => {
  try { if (await window.pywebview.api.open_release()) return; } catch {}
  els.updateResult.textContent = "无法打开浏览器，请访问 https://github.com/oucdc/More-Than-Done/releases";
});
els.createProject.addEventListener("click", createProject);
els.approve.addEventListener("click", () => approve(true));
els.reject.addEventListener("click", () => approve(false));
els.cancel.addEventListener("click", cancelRun);
els.submitAttempt.addEventListener("click", submitAttempt);
els.recordPrediction.addEventListener("click", recordPrediction);
els.loadHistory.addEventListener("click", loadEarlierHistory);
els.openPortfolio.addEventListener("click", () => { els.portfolioDialog.showModal(); refreshPortfolio(); });
els.closePortfolio.addEventListener("click", () => els.portfolioDialog.close());
els.refreshPortfolio.addEventListener("click", () => refreshPortfolio());
els.exportPortfolio.addEventListener("click", exportPortfolio);
els.createPracticeCopy.addEventListener("click", createPracticeCopy);
els.viewPracticeDiff.addEventListener("click", openPracticeDiff);
els.closePractice.addEventListener("click", () => els.practiceDialog.close());
els.practiceDialog.addEventListener("close", () => { ui.practiceContext = null; });
els.resetPractice.addEventListener("click", resetPracticeCopy);
els.reviewPendingAttempt.addEventListener("click", async () => {
  if (ui.reviewingAttempt || isBusy(ui.data?.status) || !ui.data?.lesson?.pending_review) return;
  ui.reviewingAttempt = true;
  renderLesson(ui.data.lesson, false);
  try {
    const data = await api("/api/workspace/chat", {method: "POST", body: JSON.stringify({conversation_id: ui.data?.active_conversation_id, mode_revision: ui.data?.mode_revision, message: "请先审阅我已经提交的这次尝试，并记录审阅结果。请保留我的原始作答，审阅通过后再决定是否进入下一步。"})});
    applyState(data);
  } catch (error) { toast(error.message, true); }
  finally { ui.reviewingAttempt = false; renderLesson(ui.data?.lesson || {}, isBusy(ui.data?.status)); }
});
for (const button of document.querySelectorAll("[data-learning-action]")) {
  button.addEventListener("click", () => learningAction(button.dataset.learningAction));
}
els.modelSelect.addEventListener("change", saveTopbarConfig);
els.reasoningSelect.addEventListener("change", saveTopbarConfig);
els.modeTeach.addEventListener("click", () => selectAgentMode("teach"));
els.modeDo.addEventListener("click", () => selectAgentMode("do"));
els.viewRetainedLearning.addEventListener("click", () => { els.portfolioDialog.showModal(); refreshPortfolio(); });

for (const chip of document.querySelectorAll(".welcome-chips button")) {
  chip.addEventListener("click", () => {
    if (!ui.data?.active_project) { openProjectDialog(); return; }
    if (els.message.value.trim() && !window.confirm("用示例替换当前草稿吗？")) return;
    els.message.value = chip.dataset.prompt || "";
    queueDraft();
    resizeComposer();
    els.message.focus();
  });
}

window.addEventListener("keydown", (event) => {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
    event.preventDefault();
    newConversation();
  }
});

async function boot() {
  scrollRegion(els.approvalArgs, "待批准操作内容，可滚动查看");
  scrollRegion(els.approvalRaw, "完整操作参数，可滚动查看");
  await refresh();
  refreshPortfolio(true);
  if (window.location.hash === "#settings") openSettings();
  if (window.location.hash === "#project") openProjectDialog();
  connectEvents();
  if (window.pywebview?.api?.check_updates) checkUpdates(true);
  else window.addEventListener("pywebviewready", () => checkUpdates(true), {once: true});
}

window.addEventListener("beforeunload", () => { flushDraft(); ui.eventSource?.close(); });
boot();
