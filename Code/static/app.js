const state = { files: [], aiGeneratedFiles: new Set(), review: null, activeFile: null, snapshotId: null };
let snapshotRequest = 0;
const githubHistory = new Map();
const $ = (id) => document.getElementById(id);

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[char]);
}

function renderLiterateText(value) {
  return escapeHtml(value).replace(/`([^`]+)`/g, '<code>$1</code>');
}

function translateKind(kind) {
  const labels = {
    function: 'Hàm', class: 'Lớp', return: 'Giá trị trả về', assignment: 'Phép gán',
    condition: 'Điều kiện', loop: 'Vòng lặp', call: 'Lời gọi hàm', assertion: 'Khẳng định',
    import: 'Lệnh nhập', module: 'Mô-đun', exception: 'Ngoại lệ',
    context: 'Ngữ cảnh', comprehension: 'Biểu thức tạo tập', lambda: 'Hàm ẩn danh', yield: 'Sinh giá trị',
    await: 'Chờ bất đồng bộ', delete: 'Xóa', scope: 'Phạm vi biến', flow: 'Điều khiển vòng lặp',
    contract: 'Hợp đồng pre/post',
    untraced_requirement: 'Yêu cầu chưa truy vết', untraced_behavior: 'Hành vi chưa truy vết',
    existing_assertion: 'Khẳng định hiện có',
    missing_steps: 'Thiếu bước xử lý', redundant_steps: 'Bước xử lý thừa',
    underspecification: 'Yêu cầu chưa đặc tả đủ', lacking_domain_knowledge: 'Thiếu tri thức miền',
    wrong_action_operation: 'Sai thao tác', wrong_operand_value: 'Sai toán hạng/giá trị',
    wrong_execution_flow: 'Sai luồng thực thi',
  };
  return labels[kind] || String(kind || 'Mục rà soát').replaceAll('_', ' ');
}

function translateStatus(status) {
  const labels = { pending: 'Đang chờ', confirmed: 'Đã xác nhận', unclear: 'Chưa rõ',
    edited: 'Đã chỉnh sửa', rejected: 'Đã từ chối', not_run: 'Chưa chạy', needs_review: 'Cần rà soát' };
  return labels[status] || String(status || 'Đang chờ').replaceAll('_', ' ');
}

function toast(message, isError = false) {
  const node = document.createElement('div');
  node.className = `toast${isError ? ' error' : ''}`;
  node.textContent = message;
  $('toast-region').replaceChildren(node);
  window.setTimeout(() => node.remove(), 3200);
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || `Yêu cầu thất bại (${response.status})`);
  return data;
}

function updateRepositoryField() {
  const usesNumber = /^\d+$/.test($('github-pr').value.trim());
  $('source-repo-field').classList.toggle('hidden', !usesNumber);
  $('source-repo').disabled = !usesNumber;
  $('source-repo').required = usesNumber;
}

async function loadModelDestination() {
  const destination = $('ai-destination');
  try {
    const { llm, api_kb: apiKb } = await api('/api/health');
    renderPythonTargets(apiKb);
    if (!llm?.host || !llm.model) throw new Error();
    destination.textContent = llm.local
      ? 'Yêu cầu và ngữ cảnh liên quan được xử lý trên máy này.'
      : 'Khi bật, yêu cầu và ngữ cảnh liên quan, gồm đoạn mã cần đối chiếu, được gửi tới dịch vụ mô hình. Chỉ bật khi bạn có quyền chia sẻ.';
    $('ai-model-details').textContent = `Mô hình: ${llm.model} · Đích xử lý: ${llm.host}`;
    $('ai-consent').disabled = false;
  } catch {
    destination.textContent = 'Chưa đọc được cấu hình mô hình. Bạn vẫn có thể phân tích cục bộ.';
  }
}

function renderPythonTargets(apiKb) {
  const box = $('python-targets');
  if (!box || !apiKb?.target_pythons) return;
  const defaults = new Set(apiKb.default_pythons || apiKb.target_pythons);
  box.innerHTML = apiKb.target_pythons.map((version) => `<label><input type="checkbox" data-python-target="${escapeHtml(version)}" ${defaults.has(version) ? 'checked' : ''} /> ${escapeHtml(version)}</label>`).join('');
}

function selectedPythonTargets() {
  const boxes = [...document.querySelectorAll('[data-python-target]')];
  const picked = boxes.filter((box) => box.checked).map((box) => box.dataset.pythonTarget);
  return boxes.length && picked.length ? picked : undefined;
}

function payloadFromForm() {
  return {
    prompt: $('prompt').value,
    prompt_source: $('prompt').value.trim() ? $('prompt-source').value : 'unavailable',
    ai_generated_files: [...state.aiGeneratedFiles],
    allow_external_ai: $('ai-consent').checked,
    acceptance_criteria: $('acceptance').value,
    glossary: $('glossary').value,
    target_pythons: selectedPythonTargets(),
    snapshot_id: state.snapshotId,
  };
}

async function loadSample(path) {
  const request = ++snapshotRequest;
  try {
    const data = await api(path);
    if (request !== snapshotRequest) return;
    $('github-pr').value = '';
    $('source-repo').value = '';
    updateRepositoryField();
    $('prompt').value = data.prompt;
    $('prompt-source').value = data.prompt_source;
    $('acceptance').value = data.acceptance_criteria || '';
    $('ai-consent').checked = false;
    resetRepairForm();
    applySnapshot(data);
    toast('Đã tải PR mẫu. Hãy rà soát yêu cầu và các tệp trước khi phân tích.');
  } catch (error) {
    toast(error.message, true);
  }
}

function renderManifest(manifest, target) {
  const skipped = manifest.filter((entry) => entry.status !== 'accepted');
  target.innerHTML = `<div class="manifest-row">${manifest.length - skipped.length} tệp nhận · ${skipped.length} bỏ qua</div>`
    + skipped.map((entry) => `<div class="manifest-row manifest-skipped"><code>${escapeHtml(entry.path)}</code> — ${escapeHtml(entry.detail || entry.reason)}</div>`).join('');
}

function applySnapshot(data) {
  state.snapshotId = data.id;
  state.files = data.files;
  state.aiGeneratedFiles = new Set(data.changed_files);
  const revision = data.source.head_commit ? ` · Head ${data.source.head_commit.slice(0, 8)}` : ' · PR mẫu cục bộ';
  $('import-summary').textContent = `${data.title}${revision}`;
  renderManifest(data.manifest, $('import-manifest'));
  renderScopeList();
  $('analyze-button').disabled = false;
}

function clearSnapshot() {
  snapshotRequest++;
  state.snapshotId = null;
  state.files = [];
  state.aiGeneratedFiles.clear();
  $('ai-consent').checked = false;
  $('import-summary').textContent = 'Chưa tải pull request.';
  $('import-manifest').replaceChildren();
  $('analyze-button').disabled = true;
  renderScopeList();
}

async function reviewGithubPr(reference, previous = null) {
  const button = $(previous ? 'refresh-github-pr' : 'review-github-pr');
  if (button.disabled) return;
  const label = button.textContent;
  const repository = $('source-repo').disabled ? '' : $('source-repo').value.trim();
  if (!previous) clearSnapshot();
  const request = ++snapshotRequest;
  button.disabled = true;
  button.setAttribute('aria-busy', 'true');
  button.innerHTML = '<span class="spinner" aria-hidden="true"></span> Đang tải PR…';
  if (!previous) $('import-summary').textContent = 'Đang tải pull request từ GitHub…';
  try {
    const data = await api('/api/snapshots/github-pr', {
      method: 'POST', body: JSON.stringify({ pr: reference, repository }),
    });
    if (request !== snapshotRequest) return;
    if (previous && previous.source.snapshot_kind !== 'repair' && previous.source.head_commit === data.source.head_commit
        && previous.source.base_commit === data.source.base_commit) {
      toast('Bạn đang xem phiên mới nhất của PR.');
      return;
    }
    $('github-pr').value = data.source.pr_url;
    $('source-repo').value = data.source.repository;
    updateRepositoryField();
    resetRepairForm();
    applySnapshot(data);
    if (previous) {
      const scope = previous.ai_generated_files.filter(path => data.changed_files.includes(path));
      await analyzeChange({
        ...payloadFromForm(), prompt: previous.prompt, prompt_source: previous.prompt_source,
        acceptance_criteria: previous.acceptance_criteria || '', allow_external_ai: false,
        target_pythons: previous.target_pythons || selectedPythonTargets(),
        ai_generated_files: scope.length ? scope : data.changed_files,
      });
    } else {
      toast('Đã tải PR. Hãy kiểm tra phạm vi mã AI trước khi phân tích.');
    }
  } catch (error) {
    if (request !== snapshotRequest) return;
    if (!previous) $('import-summary').textContent = 'Chưa tải được pull request.';
    toast(error.message, true);
  } finally {
    button.disabled = false;
    button.removeAttribute('aria-busy');
    button.textContent = label;
  }
}

function renderGithubHistory() {
  const source = state.review.source;
  const actions = $('github-review-actions');
  actions.hidden = !source?.pr_url;
  if (actions.hidden) return;
  const history = githubHistory.get(source.pr_url) || new Map();
  history.set(state.review.id, source.head_commit);
  githubHistory.set(source.pr_url, history);
  const select = $('github-review-history');
  select.replaceChildren(...[...history].reverse().map(([id, sha]) => new Option(
    `${sha.slice(0, 8)} · phiên ${id.slice(0, 8)}`, id, false, id === state.review.id,
  )));
}

async function analyzeChange(payload = payloadFromForm()) {
  if (!payload.snapshot_id) {
    toast('Hãy tải pull request trước.', true);
    return;
  }
  if (!payload.ai_generated_files.length) {
    toast('Hãy chọn ít nhất một tệp do AI tạo hoặc chỉnh sửa.', true);
    $('scope-list').querySelector('input')?.focus();
    return;
  }
  const button = $('analyze-button');
  button.disabled = true;
  button.innerHTML = '<span class="spinner"></span> Đang phân tích…';
  try {
    state.review = await api('/api/reviews/analyze', { method: 'POST', body: JSON.stringify(payload) });
    $('crumb-title').textContent = state.review.title;
    $('setup-card').classList.add('collapsed');
    $('analysis-section').classList.remove('hidden');
    renderReview();
    toast('Đã phân tích PR. Bạn có thể bắt đầu rà soát.');
  } catch (error) {
    toast(error.message, true);
  } finally {
    button.disabled = !state.snapshotId;
    button.innerHTML = '<span>✧</span> Phân tích PR <span class="arrow">→</span>';
  }
}

function renderReview() {
  const review = state.review;
  if (!review) return;
  $('analysis-title').textContent = review.title;
  $('analysis-mode').textContent = review.analysis_mode === 'vlp_partial'
    ? `Phân tích bằng mô hình · ${review.vlp?.model || 'Mô hình đã cấu hình'}`
    : 'Phân tích cục bộ · Gợi ý liên kết theo từ khóa';
  if (review.analysis_coverage?.truncated) {
    $('analysis-mode').textContent += ` · Chỉ phân tích ${review.analysis_coverage.analyzed_units}/${review.analysis_coverage.total_units} mệnh đề`;
  }
  $('review-short-id').textContent = `#${review.id.slice(0, 8)}`;
  $('summary-files').textContent = review.files.length;
  $('summary-statements').textContent = review.statements.length;
  $('summary-findings').textContent = review.findings.length;
  $('summary-links').textContent = review.trace_links.length;
  $('question-count').textContent = review.findings.length;
  $('file-count').textContent = review.files.length;
  renderFindings();
  renderTraces();
  renderFiles();
  renderStatements();
  renderCallGraph();
  renderChecks();
  renderRepair();
  renderGithubHistory();
}

function renderScopeList() {
  const target = $('scope-list');
  $('scope-field').classList.toggle('hidden', !state.files.length);
  target.innerHTML = state.files.map((file) => `
    <label class="scope-chip"><input type="checkbox" data-ai-path="${escapeHtml(file.path)}" ${state.aiGeneratedFiles.has(file.path) ? 'checked' : ''}><span class="scope-check">✓</span><span class="scope-file">${escapeHtml(file.path)}</span><span class="scope-tag">AI</span></label>`).join('');
}

function renderFindings() {
  const target = $('findings-list');
  if (!state.review.findings.length) {
    target.innerHTML = '<div class="empty-state">Phương pháp đối chiếu từ vựng không tìm thấy yêu cầu hoặc hành vi chưa được truy vết. Đây không phải kết luận về tính đúng đắn.</div>';
    return;
  }
  target.innerHTML = state.review.findings.map((finding) => `
    <article class="finding-card">
      <div class="finding-top"><span class="finding-kind">${escapeHtml(translateKind(finding.kind))}</span><span class="score-tag">${escapeHtml(translateStatus(finding.validation?.status || 'pending'))}</span></div>
      <p>${escapeHtml(finding.question)}</p>
      ${finding.evidence ? `<p class="finding-evidence">Bằng chứng: ${escapeHtml(finding.evidence)}</p>` : ''}
      ${Number.isFinite(finding.confidence) ? `<span class="finding-confidence">Mức tin cậy gợi ý: ${Math.round(finding.confidence * 100)}%</span>` : ''}
      <div class="finding-actions">
        <button class="tiny-button" data-finding="${escapeHtml(finding.id)}" data-status="confirmed">Liên quan</button>
        <button class="tiny-button" data-finding="${escapeHtml(finding.id)}" data-status="unclear">Cần thêm ngữ cảnh</button>
      </div>
    </article>`).join('');
}

function renderTraces() {
  const target = $('trace-list');
  $('empty-trace').classList.toggle('hidden', state.review.trace_links.length > 0);
  if (!state.review.trace_links.length) {
    target.innerHTML = '';
    return;
  }
  target.innerHTML = state.review.trace_links.map((link) => `
    <article class="trace-card">
      <div class="trace-row"><div class="trace-requirement">${escapeHtml(link.requirement)}</div><span class="score-tag">${Math.round(link.score * 100)}%</span></div>
      <span class="trace-target">↳ ${escapeHtml(link.path)}:${link.line}</span>
      ${link.semantic_judgment ? `<p class="finding-evidence">Đánh giá liên kết: ${escapeHtml(link.semantic_judgment)}</p>` : ''}
      <button class="tiny-button" data-trace="${escapeHtml(link.id)}" data-status="confirmed">${link.status === 'confirmed' ? 'Đã xác nhận' : 'Xác nhận liên kết'}</button>
      <button class="tiny-button" data-trace="${escapeHtml(link.id)}" data-status="rejected">Từ chối</button>
    </article>`).join('');
}

function renderFiles() {
  const tabs = $('file-tabs');
  if (!state.activeFile || !state.review.files.some((file) => file.path === state.activeFile)) {
    state.activeFile = state.review.files[0]?.path || null;
  }
  tabs.innerHTML = state.review.files.map((file) => `
    <button class="file-tab${file.path === state.activeFile ? ' active' : ''}" data-file="${escapeHtml(file.path)}">${escapeHtml(file.path.split('/').pop())}</button>`).join('');
  const active = state.review.files.find((file) => file.path === state.activeFile);
  $('active-file-name').textContent = active?.path || '—';
  if (!active) return;
  const highlighted = new Set(state.review.statements.filter((item) => item.path === active.path).map((item) => item.line));
  $('code-block').innerHTML = active.content.split('\n').map((line, index) => `
    <span class="code-line${highlighted.has(index + 1) ? ' highlight' : ''}"><span class="line-number">${index + 1}</span><span class="line-content">${escapeHtml(line) || ' '}</span></span>`).join('');
  renderDiff(active.path);
}

function formatDiff(diff) {
  let inHunk = false;
  return diff.split('\n').map(line => {
    if (line.startsWith('@@')) inHunk = true;
    const style = line.startsWith('@@') ? 'diff-hunk'
      : inHunk && line.startsWith('+') ? 'diff-add'
      : inHunk && line.startsWith('-') ? 'diff-del' : '';
    return `<span class="${style}">${escapeHtml(line) || ' '}</span>`;
  }).join('');
}

function renderDiff(path) {
  const diff = state.review.diff?.[path];
  $('diff-card').hidden = !diff;
  if (diff) {
    $('diff-view').innerHTML = formatDiff(diff);
  }
  $('manifest-card').hidden = !state.review.manifest?.length;
  if (state.review.manifest?.length) renderManifest(state.review.manifest, $('manifest-view'));
}

function renderStatements() {
  const target = $('document-list');
  const groups = new Map();
  const byId = new Map(state.review.statements.map((item) => [item.id, item]));
  for (const item of state.review.statements) {
    const key = `${item.path}::${item.class_context || ''}::${item.function_context || ''}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(item);
  }
  target.innerHTML = [...groups.values()].map((items, groupIndex) => {
    const first = items[0];
    const context = first.function_context
      ? `Hàm ${first.function_context}()`
      : first.class_context ? `Lớp ${first.class_context}` : 'Mã ở cấp mô-đun';
    const depthOf = (item) => { let depth = 0; let parent = byId.get(item.parent_id); while (parent && depth < 8) { depth += 1; parent = byId.get(parent.parent_id); } return depth; };
    const cards = items.map((item) => {
    const status = item.validation?.status || 'pending';
    const text = item.revised_text || item.text;
    return `<article class="document-item${status === 'confirmed' ? ' confirmed' : ''}" data-statement-card="${escapeHtml(item.id)}" data-depth="${Math.min(depthOf(item), 6)}">
      <div class="document-top"><span class="kind-pill">${escapeHtml(translateKind(item.kind))}</span><span class="scope-mini ${item.ai_generated_scope ? 'scope-mini-ai' : ''}">${item.ai_generated_scope ? 'PHẦN AI TẠO' : 'NGỮ CẢNH'}</span>${item.in_diff ? '<span class="scope-mini scope-mini-diff">TRONG DIFF</span>' : ''}<span class="validation-pill ${status === 'confirmed' ? 'confirmed' : ''}">${escapeHtml(translateStatus(status))}</span></div>
      <div class="doc-location">${escapeHtml(item.path)}:${item.line}${item.end_line !== item.line ? `–${item.end_line}` : ''}</div>
      <p class="doc-text">${renderLiterateText(text)}</p>
      ${item.python_level ? '<div class="field-help">Khối Python cần giải nghĩa theo tài liệu API; hiện đang giữ nguyên biểu thức để tránh diễn giải sai.</div>' : ''}
      <div class="doc-actions">
        <button class="tiny-button" data-statement="${escapeHtml(item.id)}" data-status="confirmed">Xác nhận</button>
        <button class="tiny-button" data-statement="${escapeHtml(item.id)}" data-status="unclear">Chưa rõ</button>
        <button class="tiny-button" data-statement="${escapeHtml(item.id)}" data-status="edit">Chỉnh sửa</button>
      </div>
    </article>`;
    }).join('');
    return `<details class="document-group" ${groupIndex === 0 || (state.review.parent_review_id && items.some(item => item.in_diff)) ? 'open' : ''}><summary>${escapeHtml(context)} <span>${items.length} mục · ${escapeHtml(first.path)}</span></summary><div class="document-group-items">${cards}</div></details>`;
  }).join('');
}

function renderCallGraph() {
  const edges = state.review.call_edges;
  $('callgraph-list').innerHTML = edges.length
    ? edges.map((edge) => `<div class="call-edge">${escapeHtml(edge.from_path.split('/').pop())}:${edge.line} <b>→</b> ${escapeHtml(edge.symbol)} <b>→</b> ${escapeHtml(edge.to_path.split('/').pop())}:${edge.to_line}</div>`).join('')
    : '<div class="call-edge">Không phát hiện lời gọi hàm giữa các tệp trong bộ mã nguồn này.</div>';
}

const CHECK_STATUS = { awaiting_reviewer_approval: 'Chờ phê duyệt', approved: 'Đã phê duyệt', needs_formalization: 'Cần hình thức hóa',
  unsupported: 'Chưa hỗ trợ', counterexample: 'Có phản ví dụ', no_counterexample_found: 'Không tìm thấy phản ví dụ trong lượt kiểm tra', confirmed_all_paths: 'Đã duyệt hết đường đi (trong giới hạn ký hiệu)', timeout: 'Hết thời gian', error: 'Lỗi công cụ', unknown: 'Không kết luận (unknown)', ran: 'Đã chạy' };

function renderResult(result) {
  if (!result) return '';
  const detail = result.status === 'counterexample'
    ? `<br>Phản ví dụ: <code>${escapeHtml(result.call || '')}</code>${result.assertion_line ? ` · assert dòng ${result.assertion_line}` : ''}${result.violation ? ` · ${escapeHtml(result.violation)}` : ''}`
    : result.reason ? `<br>${escapeHtml(result.reason)}` : '';
  return `<div class="field-help"><b>${escapeHtml(CHECK_STATUS[result.status] || result.status)}</b> · ${escapeHtml(result.tool)} ${escapeHtml(result.tool_version)}, tối đa ${result.per_condition_timeout}s/điều kiện${detail}</div>`;
}

function renderChecks() {
  const checks = state.review.derived_checks || [];
  $('crosshair-state').textContent = `CrossHair · ${CHECK_STATUS[state.review.crosshair?.status] || translateStatus(state.review.crosshair?.status || 'not_run')}`;
  $('checks-list').innerHTML = checks.map((check) => {
    const runnable = ['awaiting_reviewer_approval', 'approved'].includes(check.status);
    const title = check.kind === 'contract' ? 'Hợp đồng pre/post' : 'Khẳng định từ mô tả đã xác nhận';
    return `<div class="check-card"><label class="check-approval">${runnable ? `<input type="checkbox" data-approve="${escapeHtml(check.id)}" />` : ''}<span>${runnable ? 'Phê duyệt chạy · ' : ''}<strong>${title}</strong></span></label><code>${escapeHtml(check.path)}:${check.line}${check.function ? ` · ${escapeHtml(check.function)}()` : ''}</code><br>${escapeHtml(check.property)}<br><span class="score-tag">${escapeHtml(CHECK_STATUS[check.status] || check.status)}</span>${check.reason ? `<div class="field-help">${escapeHtml(check.reason)}</div>` : ''}${renderResult(check.result)}</div>`;
  }).join('');
  const confirmed = state.review.statements.filter((item) => item.path.endsWith('.py') && item.validation?.status === 'confirmed' && item.function_context && (!item.class_context || !item.class_context.includes('.')));
  $('contract-statement').innerHTML = confirmed.length
    ? confirmed.map((item) => `<option value="${escapeHtml(item.id)}">${escapeHtml(item.path)}:${item.line} · ${escapeHtml((item.class_context ? `${item.class_context}.` : '') + item.function_context)}() · ${escapeHtml(item.text.slice(0, 60))}</option>`).join('')
    : '<option value="">Chưa có mệnh đề đã xác nhận trong hàm/phương thức</option>';
  renderStaticChecks();
}

function renderStaticChecks() {
  const api = state.review.api_checks;
  const hasPython = state.review.ai_generated_files.some(path => path.endsWith('.py'));
  let apiSummary = 'Kiểm tra API thư viện chuẩn áp dụng cho Python.';
  if (api && hasPython) {
    const pythons = (api.pythons || []).join(', ');
    apiSummary = api.checked_calls
      ? `Đã kiểm tra ${api.checked_calls} lời gọi API Python${pythons ? ` trên Python ${pythons}` : ''}, ghi nhận ${api.violations.length} vi phạm và ${(api.warnings || []).length} cảnh báo.`
      : 'Chưa có lời gọi API Python nào đủ điều kiện kiểm tra.';
    if (api.coverage?.stdlib_calls) {
      apiSummary += ` KB phủ ${api.coverage.in_kb}/${api.coverage.stdlib_calls} lời gọi thư viện chuẩn.`;
    }
    if (api.unresolved.length) {
      apiSummary += ` Có ${api.unresolved.length} lời gọi có ứng viên API nhưng chưa được đối chiếu.`;
    }
  }
  const card = (v) => `<div class="check-card ${v.status === 'warning' ? 'check-warning' : ''}"><code>${escapeHtml(v.path)}:${v.line}</code> <strong>${v.status === 'warning' ? 'Cảnh báo' : 'Vi phạm'}</strong> ${escapeHtml(v.message)}<br><a href="${escapeHtml(v.source_url)}" target="_blank" rel="noopener noreferrer">Tài liệu API</a></div>`;
  const misses = [...new Set((api?.kb_misses || []).map((m) => m.qualname))];
  $('api-checks').innerHTML = `<div class="field-help">${apiSummary}</div>`
    + (api?.violations || []).map(card).join('') + (api?.warnings || []).map(card).join('')
    + (misses.length ? `<div class="field-help">Ngoài KB, chưa kiểm tra: ${misses.slice(0, 12).map((name) => `<code>${escapeHtml(name)}</code>`).join(', ')}${misses.length > 12 ? '…' : ''}</div>` : '');
  const grammar = state.review.grammar_coverage;
  $('grammar-coverage').innerHTML = grammar
    ? `<div class="field-help">Đã mô tả ${grammar.described}/${grammar.statements} câu lệnh. ${grammar.unsupported.length ? 'Chưa hỗ trợ: ' + grammar.unsupported.map((u) => `${escapeHtml(u.node)} (${escapeHtml(u.path)}:${u.line})`).join(', ') : 'Không có câu lệnh nào ngoài bộ quy tắc.'}</div>`
    : '';
}

async function runChecks() {
  if (!state.review) return;
  const reviewId = state.review.id;
  const approved = [...document.querySelectorAll('[data-approve]:checked')].map((box) => box.dataset.approve);
  if (!approved.length) { toast('Hãy tích phê duyệt ít nhất một kiểm tra trước khi chạy.', true); return; }
  if (!window.confirm('CrossHair sẽ chạy mã Python của phiên này trên máy của bạn. Bạn có tin cậy mã và muốn tiếp tục không?')) return;
  $('run-checks').disabled = true;
  try {
    await api(`/api/reviews/${reviewId}/checks/run`, { method: 'POST', body: JSON.stringify({ approved_check_ids: approved }) });
    await reloadReview(reviewId);
    toast('Đã chạy xong. Xem kết quả từng kiểm tra.');
  } catch (error) {
    toast(error.message, true);
  } finally {
    $('run-checks').disabled = false;
  }
}

async function suggestLocalContract() {
  if (!state.review) return;
  const statementId = $('contract-statement').value;
  if (!statementId) { toast('Hãy xác nhận ít nhất một mệnh đề trong hàm cấp mô-đun trước.', true); return; }
  $('suggest-local-contract').disabled = true;
  try {
    const result = await api(`/api/reviews/${state.review.id}/checks/suggest_local_contract`, {
      method: 'POST',
      body: JSON.stringify({ statement_id: statementId }),
    });
    const contract = result.contract || {};
    $('contract-pre').value = contract.pre || '';
    $('contract-post').value = contract.post || '';
    $('contract-raises').value = (contract.raises || []).join(', ');
    $('contract-suggestion-note').textContent = result.rationale || '';
    toast('Đã tạo bản nháp hợp đồng cục bộ; hãy kiểm tra rồi bấm Thêm hợp đồng.');
  } catch (error) {
    toast(error.message, true);
  } finally {
    $('suggest-local-contract').disabled = false;
  }
}

async function addContract() {
  if (!state.review) return;
  const raises = $('contract-raises').value.split(',').map((x) => x.trim()).filter(Boolean);
  try {
    await api(`/api/reviews/${state.review.id}/checks/contract`, { method: 'POST', body: JSON.stringify({
      goal_id: $('contract-goal').value || null, statement_id: $('contract-statement').value, pre: $('contract-pre').value, post: $('contract-post').value, raises }) });
    $('contract-suggestion-note').textContent = '';
    await prepareChecks();
    toast('Đã thêm hợp đồng; hãy phê duyệt rồi chạy kiểm tra.');
  } catch (error) {
    toast(error.message, true);
  }
}

async function saveDecision(button) {
  const review = state.review;
  if (!review) return;
  const isTrace = button.dataset.trace;
  const isStatement = button.dataset.statement;
  const isFinding = button.dataset.finding;
  const itemId = isTrace || isStatement || isFinding;
  let status = button.dataset.status;
  let text;
  if (status === 'edit') {
    text = window.prompt('Mô tả hành vi mong muốn. Bạn có thể dùng nội dung này để đề xuất sửa mã, xem diff rồi áp dụng vào phiên mới.');
    if (text === null) return;
    status = 'edited';
  }
  try {
    const result = await api(`/api/reviews/${review.id}/validation`, {
      method: 'POST', body: JSON.stringify({ item_id: itemId, status, text }),
    });
    await reloadReview(review.id);
    if (status === 'edited') {
      $('repair-source').value = JSON.stringify({statement_id: itemId});
    }
    toast('Đã lưu quyết định rà soát cho phiên thử nghiệm này.');
  } catch (error) {
    toast(error.message, true);
  }
}

async function prepareChecks() {
  if (!state.review) return;
  const reviewId = state.review.id;
  try {
    const result = await api(`/api/reviews/${reviewId}/checks/propose`, { method: 'POST', body: '{}' });
    await reloadReview(reviewId);
    toast(result.checks.length ? 'Đã chuẩn bị các khẳng định được người rà soát chấp thuận. CrossHair chưa chạy.' : 'Không có khẳng định nào đã xác nhận để chuẩn bị; mã nguồn chưa được thực thi.');
  } catch (error) {
    toast(error.message, true);
  }
}

async function deleteReview() {
  if (!state.review || !window.confirm('Xóa phiên thử nghiệm hiện tại khỏi bộ nhớ?')) return;
  try {
    await api(`/api/reviews/${state.review.id}`, { method: 'DELETE', body: '{}' });
    state.review = null;
    $('analysis-section').classList.add('hidden');
    $('setup-card').classList.remove('collapsed');
    $('crumb-title').textContent = 'Rà soát mới';
    toast('Đã xóa phiên thử nghiệm khỏi bộ nhớ.');
  } catch (error) {
    toast(error.message, true);
  }
}

$('new-review-nav').addEventListener('click', async () => {
  if (state.review) {
    if (!window.confirm('Bắt đầu lượt rà soát mới và xóa phiên hiện tại khỏi bộ nhớ?')) return;
    try {
      await api(`/api/reviews/${state.review.id}`, { method: 'DELETE', body: '{}' });
    } catch (error) {
      toast(error.message, true);
      return;
    }
    state.review = null;
    $('analysis-section').classList.add('hidden');
  }
  $('setup-card').classList.remove('collapsed');
  clearSnapshot();
  $('github-pr').value = '';
  $('source-repo').value = '';
  updateRepositoryField();
  $('review-options').open = false;
  $('setup-card').scrollIntoView({ behavior: 'smooth' });
});
$('github-pr').addEventListener('input', () => {
  updateRepositoryField();
  clearSnapshot();
});
$('source-repo').addEventListener('input', clearSnapshot);
updateRepositoryField();
loadModelDestination();
$('review-github-pr').addEventListener('click', () => {
  const reference = $('github-pr');
  const repository = $('source-repo');
  reference.value = reference.value.trim();
  repository.value = repository.value.trim();
  if (reference.reportValidity() && repository.reportValidity()) reviewGithubPr(reference.value);
});
$('refresh-github-pr').addEventListener('click', () => reviewGithubPr(state.review.source.pr_url, state.review));
$('github-review-history').addEventListener('change', async (event) => {
  await openReview(event.target.value);
});
$('analyze-button').addEventListener('click', () => analyzeChange());
$('propose-checks').addEventListener('click', prepareChecks);
$('run-checks').addEventListener('click', runChecks);
$('suggest-local-contract').addEventListener('click', suggestLocalContract);
$('add-contract').addEventListener('click', addContract);
$('delete-review').addEventListener('click', deleteReview);
$('copy-code').addEventListener('click', async () => {
  const file = state.review?.files.find((entry) => entry.path === state.activeFile);
  if (!file) return;
  await navigator.clipboard.writeText(file.content).catch(() => {});
  toast('Đã sao chép mã vào bộ nhớ tạm.');
});
$('file-tabs').addEventListener('click', (event) => {
  const button = event.target.closest('[data-file]');
  if (!button || !state.review) return;
  state.activeFile = button.dataset.file;
  renderFiles();
});
$('scope-list').addEventListener('change', (event) => {
  const checkbox = event.target.closest('[data-ai-path]');
  if (!checkbox) return;
  if (checkbox.checked) state.aiGeneratedFiles.add(checkbox.dataset.aiPath);
  else state.aiGeneratedFiles.delete(checkbox.dataset.aiPath);
});
document.body.addEventListener('click', (event) => {
  const button = event.target.closest('[data-statement], [data-trace], [data-finding]');
  if (button) saveDecision(button);
});

$('export-review').addEventListener('click', async () => {
  if (!state.review) return;
  try {
    const review = await api(`/api/reviews/${state.review.id}`);
    const url = URL.createObjectURL(new Blob([JSON.stringify(review, null, 2)], { type: 'application/json' }));
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = `codetrust-${review.id}.json`;
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (error) {
    toast(error.message, true);
  }
});

const REPAIR_LABELS = {proposed: 'Chờ duyệt', applying: 'Đang áp dụng', applied: 'Đã áp dụng',
  rejected: 'Đã bác bỏ', stale: 'Đã hết hiệu lực', awaiting_revalidation: 'Cần xác nhận lại',
  needs_formalization: 'Cần nhập lại thuộc tính', awaiting_approval: 'Chờ phê duyệt kiểm tra',
  counterexample: 'Còn phản ví dụ', confirmed_all_paths: 'Đã duyệt hết đường đi trong giới hạn',
  no_counterexample_found: 'Không tìm thấy phản ví dụ trong lượt chạy', timeout: 'Hết thời gian',
  unsupported: 'Chưa hỗ trợ', error: 'Lỗi công cụ'};

function resetRepairForm() {
  for (const id of ['repair-note', 'contract-pre', 'contract-post', 'contract-raises']) $(id).value = '';
  $('repair-ai-consent').checked = false;
  $('contract-suggestion-note').textContent = '';
}

async function reloadReview(id) {
  const review = await api(`/api/reviews/${id}`);
  if (state.review?.id !== id) return;
  state.review = review;
  renderReview();
}

async function openReview(id) {
  try {
    const review = await api(`/api/reviews/${id}`);
    resetRepairForm();
    state.review = review;
    state.activeFile = null;
    $('crumb-title').textContent = review.title;
    renderReview();
    $('repair-panel').scrollIntoView({behavior: 'smooth', block: 'start'});
  } catch (error) { toast(error.message, true); }
}

function renderRepair() {
  const r = state.review;
  if (!r) return;
  const oldSource = $('repair-source').value;
  const options = [];
  for (const s of r.statements) if (s.path.endsWith('.py') && s.validation?.status === 'edited')
    options.push([{statement_id:s.id}, `Mô tả đã chỉnh · ${s.path}:${s.line}`]);
  for (const f of r.findings) if (f.validation?.status === 'confirmed')
    options.push([{finding_id:f.id}, `Câu hỏi đã xác nhận · ${f.question.slice(0,90)}`]);
  for (const c of r.derived_checks || []) if (c.result?.status === 'counterexample')
    options.push([{check_id:c.id}, `Phản ví dụ · ${c.path}:${c.line}`]);
  $('repair-source').innerHTML = options.length ? options.map(([value,label]) =>
    `<option value="${escapeHtml(JSON.stringify(value))}">${escapeHtml(label)}</option>`).join('')
    : '<option value="">Chưa có nguồn sửa đủ điều kiện</option>';
  if (options.some(([value]) => JSON.stringify(value) === oldSource)) $('repair-source').value = oldSource;
  const targets = r.statements.filter(s => s.path.endsWith('.py') && s.kind === 'function' && !s.class_context && !s.function_context && s.ai_generated_scope && !s.text.includes('bất đồng bộ'));
  $('repair-target').innerHTML = targets.map(s => {
    const name = s.text.match(/`([\w]+)\(/)?.[1];
    return name ? `<option value="${escapeHtml(JSON.stringify({path:s.path,function:name}))}">${escapeHtml(s.path)} · ${escapeHtml(name)}()</option>` : '';
  }).join('');
  $('propose-repair').disabled = !options.length || !targets.length || (r.repair_round || 0) >= r.max_repair_rounds;
  const lineage = [`<span>Vòng ${r.repair_round || 0}/${r.max_repair_rounds} · Phiên ${escapeHtml(r.id.slice(0,8))}</span>`];
  if (r.parent_review_id) {
    lineage.push(`<button class="button button-secondary" data-review-docs>Rà soát mô tả mới</button>`);
    lineage.push(`<button class="button button-secondary" data-open-review="${escapeHtml(r.parent_review_id)}">Xem phiên cha</button>`);
  }
  for (const child of r.children || []) lineage.push(`<button class="button button-secondary" data-open-review="${escapeHtml(child.id)}">Mở vòng ${child.round} · ${escapeHtml(child.id.slice(0,8))}</button>`);
  $('repair-lineage').innerHTML = lineage.join('');
  $('repair-feedback').textContent = (r.repair_round || 0) >= r.max_repair_rounds
    ? 'Đã đạt giới hạn vòng sửa. Hãy rà soát thủ công các mục còn lại.'
    : 'Đề xuất chỉ sửa một hàm đồng bộ cấp module. Áp dụng tạo phiên mới, chưa thực thi mã.';
  const goals = r.required_checks || [];
  const oldGoal = $('contract-goal').value;
  $('contract-goal').innerHTML = '<option value="">Hợp đồng mới</option>' + goals.map(g => `<option value="${escapeHtml(g.id)}">${escapeHtml(g.function)} · ${escapeHtml(g.property)}</option>`).join('');
  if (goals.some(g=>g.id===oldGoal)) $('contract-goal').value=oldGoal;
  $('repair-goals').innerHTML = (r.parent_review_id ? '<p class="repair-warning">Đây là snapshot mới. Xác nhận lại mô tả và thuộc tính rồi phê duyệt chạy kiểm tra.</p>' : '')
    + goals.map(g=>`<div class="repair-goal"><strong>${escapeHtml(REPAIR_LABELS[g.status] || g.status)}</strong><p>${escapeHtml(g.function)} · ${escapeHtml(g.property)}</p>${g.reformulated ? '<p>Reviewer đã diễn đạt lại thuộc tính; kết quả mới không so sánh trực tiếp với assertion cũ.</p>' : ''}${g.contract ? `<button class="tiny-button" data-draft-goal="${escapeHtml(g.id)}">Điền hợp đồng gốc vào bản nháp</button>` : '<p class="field-help">Nếu assertion đã mất hoặc đổi, chọn mục tiêu này ở form hợp đồng để diễn đạt lại. Mục tiêu chưa được kiểm tra không phải đã sửa xong.</p>'}</div>`).join('')
    + (goals.length ? `<p class="repair-meta">${r.repair_verification?.checked || 0}/${goals.length} mục tiêu đã kiểm tra trong giới hạn. Kết quả không chứng minh toàn bộ chương trình.</p>` : '');
  $('repair-proposals').innerHTML = (r.repairs || []).slice().reverse().map(p => {
    const diff = formatDiff(p.diff || '');
    return `<article class="repair-proposal"><header><h4>${escapeHtml(p.path)} · ${escapeHtml(p.function)}()</h4><strong>${escapeHtml(REPAIR_LABELS[p.status] || p.status)}</strong></header><p>${escapeHtml(p.explanation)}</p><p class="repair-meta">${escapeHtml(p.provenance?.model || '')} · ${escapeHtml(p.provenance?.endpoint_host || '')} · ${escapeHtml(p.created_at || '')}<br>Snapshot gốc: ${escapeHtml(p.base_snapshot_sha256)}<br>Candidate: ${escapeHtml(p.candidate_sha256)}</p><details ${p.status === 'proposed' ? 'open' : ''}><summary>Diff so với snapshot hiện tại khi đề xuất</summary><pre class="repair-diff" tabindex="0">${diff}</pre></details><div class="repair-actions">${p.status === 'proposed' ? `<button class="button button-primary" data-apply-repair="${escapeHtml(p.id)}">Áp dụng vào phiên mới</button><button class="button button-secondary" data-reject-repair="${escapeHtml(p.id)}">Bác bỏ đề xuất</button>` : ''}${p.child_review_id ? `<button class="button button-secondary" data-open-review="${escapeHtml(p.child_review_id)}">Mở phiên sau sửa</button>` : ''}</div>${p.rejection_reason ? `<p>Lý do: ${escapeHtml(p.rejection_reason)}</p>` : ''}</article>`;
  }).join('');
}

$('propose-repair').addEventListener('click',async()=>{
  const r = state.review;
  if (!r || !$('repair-source').value) return;
  if (!$('repair-ai-consent').checked) { toast('Hãy đồng ý gửi ngữ cảnh đến mô hình cho lần đề xuất này.',true); return; }
  const button=$('propose-repair'); button.disabled=true; button.textContent='Đang tạo đề xuất…';
  $('repair-feedback').textContent='Mô hình đang tạo bản nháp. Mã nguồn chưa thay đổi.';
  try {
    await api(`/api/reviews/${r.id}/repair/propose`,{method:'POST',body:JSON.stringify({
      ...JSON.parse($('repair-source').value), ...JSON.parse($('repair-target').value || '{}'),
      reviewer_note:$('repair-note').value, allow_external_ai:true})});
    await reloadReview(r.id);
    $('repair-ai-consent').checked=false;
    toast('Đã tạo bản nháp. Xem diff trước khi áp dụng.');
  } catch(error) { toast(error.message,true); }
  finally { button.textContent='Tạo đề xuất sửa'; renderRepair(); }
});

$('repair-panel').addEventListener('click',async(event)=>{
  if (event.target.closest('[data-review-docs]')) {
    document.querySelectorAll('.document-group').forEach(group=>{ group.open=true; });
    $('document-list').scrollIntoView({behavior:'smooth',block:'start'});
    return;
  }
  const nav=event.target.closest('[data-open-review]');
  if(nav) { await openReview(nav.dataset.openReview); return; }
  const draft=event.target.closest('[data-draft-goal]');
  if(draft) {
    const g=state.review.required_checks.find(g=>g.id===draft.dataset.draftGoal);
    $('contract-goal').value=g.id;
    $('contract-pre').value=g.contract.pre; $('contract-post').value=g.contract.post;
    $('contract-raises').value=g.contract.raises.join(', ');
    const s=state.review.statements.find(s=>s.validation?.status==='confirmed' && s.path===g.path && s.function_context===g.function);
    if(s) $('contract-statement').value=s.id;
    $('contract-suggestion-note').textContent='Bản nháp từ phiên cha. Chọn mệnh đề đã xác nhận trong đúng hàm rồi bấm Thêm hợp đồng.';
    $('contract-goal').scrollIntoView({behavior:'smooth',block:'center'});
    return;
  }
  const button=event.target.closest('[data-apply-repair], [data-reject-repair]');
  if(!button) return;
  const r=state.review;
  const id=button.dataset.applyRepair || button.dataset.rejectRepair;
  const proposal=r.repairs.find(p=>p.id===id);
  const applying=Boolean(button.dataset.applyRepair);
  let reason='';
  if(applying && !window.confirm('Áp dụng diff đã xem vào phiên mới? Phiên cha được giữ lại. Mã chưa được chạy.')) return;
  if(!applying) { reason=window.prompt('Lý do bác bỏ (tùy chọn):',''); if(reason===null) return; }
  button.disabled=true;
  try {
    const result=await api(`/api/reviews/${r.id}/repair/${applying?'apply':'reject'}`,{method:'POST',body:JSON.stringify({
      repair_id:id, approved:applying, expected_snapshot_sha256:proposal.base_snapshot_sha256, reason})});
    if(applying && state.review?.id===r.id) { await openReview(result.id); toast('Đã tạo phiên mới. Xác nhận lại rồi mới chạy kiểm tra.'); }
    else await reloadReview(r.id);
  } catch(error) { toast(error.message,true); await reloadReview(r.id).catch(()=>{}); }
  finally { button.disabled=false; }
});

const sampleRoutes = new Map([
  ['pr', '/api/sample'],
  ['figure3', '/api/sample/figure3'],
  ['repair', '/api/sample/repair'],
]);
const sampleRoute = sampleRoutes.get(new URLSearchParams(window.location.search).get('sample'));
if (sampleRoute) loadSample(sampleRoute);
