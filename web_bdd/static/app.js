/* ── BDD Test Runner - Frontend ──────────────────────────── */

const $ = (sel) => document.querySelector(sel);

// State
let currentFeature = null;       // { path, content, originalContent }
let featureCache = {};           // { path: { content, originalContent } }
let executionQueue = [];         // [{ featurePath, scenarioName, tags, line }]
let currentRunId = null;
let eventSource = null;
let treeData = [];               // Raw tree data from API
let fileScenarioCache = {};      // { path: [{ name, tags, line }] }
const treeCheckboxMap = new Map(); // path -> checkbox element
const uploadedExcels = {};        // { featurePath: filename }
let reportData = null;           // Last rendered report data

// DOM refs
const treeEl = $('#tree');
const editorEl = $('#editor');
const editorTitle = $('#editor-title');
const scenariosList = $('#scenarios-list');
const consoleEl = $('#console');
const btnRun = $('#btn-run');
const btnStop = $('#btn-stop');
const btnRestore = $('#btn-restore');
const btnRefresh = $('#btn-refresh-tree');
const btnClear = $('#btn-clear-console');
const btnClearQueue = $('#btn-clear-queue');
const btnCheckAll = $('#btn-check-all');
const queueHeader = $('#queue-header');
const queueToggle = $('#queue-toggle');
const queueCount = $('#queue-count');
const queueList = $('#queue-list');
const editorHighlight = $('#editor-highlight');
const editorCode = $('#editor-code');
const btnLoadExcel = $('#btn-load-excel');
const excelInput = $('#excel-input');
const excelBadge = $('#excel-badge');
const excelBadgeName = $('#excel-badge-name');

// ── Gherkin Syntax Highlighting ─────────────────────────────

function highlightGherkin(text) {
    // Escape HTML
    let html = text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');

    // Process line by line for context-aware highlighting
    const lines = html.split('\n');
    const highlighted = lines.map(line => {
        const trimmed = line.trimStart();

        // Comments
        if (trimmed.startsWith('#')) {
            return `<span class="gh-comment">${line}</span>`;
        }

        // Tags
        if (trimmed.startsWith('@')) {
            return line.replace(/@[\w._-]+/g, '<span class="gh-tag">$&</span>');
        }

        // Table rows
        if (trimmed.startsWith('|')) {
            return line.replace(/(\|)([^|]*)/g, (_, sep, cell) =>
                `<span class="gh-table-sep">${sep}</span><span class="gh-table">${cell}</span>`
            );
        }

        // Feature-level keywords (Caracteristica, Feature) - handle HTML-escaped í
        const kwFeature = line.match(/^(\s*)(Caracter(?:í|&iacute;|i)stica|Feature)\s*:/i);
        if (kwFeature) {
            const indent = kwFeature[1];
            const kw = kwFeature[2];
            const rest = line.slice(indent.length + kw.length);
            return `${indent}<span class="gh-keyword">${kw}</span>${rest}`;
        }

        // Scenario keywords
        const kwScenario = line.match(/^(\s*)(Escenario|Scenario|Esquema del Escenario|Scenario Outline)\s*:/i);
        if (kwScenario) {
            const indent = kwScenario[1];
            const kw = kwScenario[2];
            const rest = line.slice(indent.length + kw.length);
            return `${indent}<span class="gh-scenario">${kw}</span>${rest}`;
        }

        // Background
        const kwBg = line.match(/^(\s*)(Antecedentes|Background)\s*:/i);
        if (kwBg) {
            const indent = kwBg[1];
            const kw = kwBg[2];
            const rest = line.slice(indent.length + kw.length);
            return `${indent}<span class="gh-keyword">${kw}</span>${rest}`;
        }

        // Step keywords (Dado, Cuando, Entonces, Y, Pero, *)
        const kwStep = line.match(/^(\s*)(Dado que|Dado|Cuando|Entonces|Y |Pero |Given |When |Then |And |But |\* )/i);
        if (kwStep) {
            const indent = kwStep[1];
            const kw = kwStep[2];
            const rest = line.slice(indent.length + kw.length);
            // Highlight quoted strings in the step body
            const restHighlighted = rest.replace(/"([^"]*)"/g, '"<span class="gh-string">$1</span>"');
            return `${indent}<span class="gh-step">${kw}</span>${restHighlighted}`;
        }

        // Quoted strings in other lines
        return line.replace(/"([^"]*)"/g, '"<span class="gh-string">$1</span>"');
    });

    return highlighted.join('\n');
}

function syncHighlight() {
    const text = editorEl.value;
    editorCode.innerHTML = highlightGherkin(text) + '\n';
}

function syncScroll() {
    editorHighlight.scrollTop = editorEl.scrollTop;
    editorHighlight.scrollLeft = editorEl.scrollLeft;
}

// ── Scenario parsing (shared) ───────────────────────────────

function parseScenariosFromContent(content) {
    const lines = content.split('\n');
    const scenarios = [];
    let currentTags = [];

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();

        if (line.startsWith('@')) {
            currentTags = line.match(/@[\w._-]+/g) || [];
        } else if (/^Escenario:|^Scenario:|^Esquema del Escenario:|^Scenario Outline:/i.test(line)) {
            const name = line.replace(/^(Escenario|Scenario|Esquema del Escenario|Scenario Outline)\s*:\s*/i, '');
            scenarios.push({ name, tags: [...currentTags], line: i });
            currentTags = [];
        } else if (!line.startsWith('#') && line !== '') {
            if (currentTags.length > 0 && !line.startsWith('@')) {
                currentTags = [];
            }
        }
    }
    return scenarios;
}

// ── Tree ────────────────────────────────────────────────────

async function loadTree() {
    treeEl.innerHTML = '<div style="padding:10px;color:var(--text-dim)">Cargando...</div>';
    try {
        const res = await fetch('/api/tree');
        treeData = await res.json();
        treeCheckboxMap.clear();
        fileScenarioCache = {};
        treeEl.innerHTML = '';
        renderTree(treeData, treeEl, 0);
    } catch (err) {
        treeEl.innerHTML = `<div style="padding:10px;color:var(--red)">Error: ${err.message}</div>`;
    }
}

function renderTree(items, parentEl, depth) {
    items.forEach(item => {
        const div = document.createElement('div');
        div.className = 'tree-item';

        const label = document.createElement('div');
        label.className = 'tree-label';
        label.style.paddingLeft = `${8 + depth * 4}px`;

        // Checkbox
        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.className = 'tree-checkbox';
        treeCheckboxMap.set(item.path, checkbox);

        checkbox.addEventListener('click', (e) => {
            e.stopPropagation();
            handleTreeCheckbox(item, checkbox.checked);
        });

        const icon = document.createElement('span');
        icon.className = 'tree-icon';

        const name = document.createElement('span');
        name.className = 'tree-name';
        name.textContent = item.name;

        if (item.type === 'directory') {
            icon.textContent = '\u25BC';
            label.appendChild(checkbox);
            label.appendChild(icon);
            label.appendChild(name);
            div.appendChild(label);

            const children = document.createElement('div');
            children.className = 'tree-children';
            renderTree(item.children, children, depth + 1);
            div.appendChild(children);

            label.addEventListener('click', (e) => {
                if (e.target === checkbox) return;
                const collapsed = children.classList.toggle('collapsed');
                icon.textContent = collapsed ? '\u25B6' : '\u25BC';
            });
        } else {
            icon.textContent = '\u2759';
            icon.style.color = 'var(--green)';
            label.appendChild(checkbox);
            label.appendChild(icon);
            label.appendChild(name);
            div.appendChild(label);

            label.addEventListener('click', (e) => {
                if (e.target === checkbox) return;
                const prev = treeEl.querySelector('.tree-label.active');
                if (prev) prev.classList.remove('active');
                label.classList.add('active');
                loadFeature(item.path);
            });
        }

        parentEl.appendChild(div);
    });
}

// ── Tree Checkbox Logic ─────────────────────────────────────

async function handleTreeCheckbox(item, checked) {
    if (item.type === 'directory') {
        // Set all descendant checkboxes visually first
        setDescendantCheckboxes(item, checked);
        // Process all descendant files
        const files = collectFiles(item);
        if (checked) {
            await Promise.all(files.map(f => addFileToQueue(f.path)));
        } else {
            files.forEach(f => removeFileFromQueue(f.path));
        }
    } else {
        if (checked) {
            await addFileToQueue(item.path);
        } else {
            removeFileFromQueue(item.path);
        }
    }
    updateTreeCheckboxStates();
    renderQueue();
    refreshScenarioHighlights();
}

function setDescendantCheckboxes(item, checked) {
    if (!item.children) return;
    item.children.forEach(child => {
        const cb = treeCheckboxMap.get(child.path);
        if (cb) {
            cb.checked = checked;
            cb.indeterminate = false;
        }
        if (child.type === 'directory') {
            setDescendantCheckboxes(child, checked);
        }
    });
}

function collectFiles(item) {
    const files = [];
    if (item.type === 'file') {
        files.push(item);
    } else if (item.children) {
        item.children.forEach(child => files.push(...collectFiles(child)));
    }
    return files;
}

async function addFileToQueue(filePath) {
    let scenarios = fileScenarioCache[filePath];
    if (!scenarios) {
        try {
            const res = await fetch(`/api/feature/${encodeURIComponent(filePath)}`);
            const data = await res.json();
            if (data.error) return;

            if (!featureCache[filePath]) {
                featureCache[filePath] = {
                    content: data.content,
                    originalContent: data.content,
                };
            }

            scenarios = parseScenariosFromContent(data.content);
            fileScenarioCache[filePath] = scenarios;
        } catch (err) {
            return;
        }
    }

    scenarios.forEach(sc => {
        if (!isInQueue(filePath, sc.name)) {
            executionQueue.push({
                featurePath: filePath,
                scenarioName: sc.name,
                tags: [...sc.tags],
                line: sc.line,
            });
        }
    });
}

function removeFileFromQueue(filePath) {
    executionQueue = executionQueue.filter(q => q.featurePath !== filePath);
}

function updateTreeCheckboxStates() {
    function updateItem(item) {
        const cb = treeCheckboxMap.get(item.path);
        if (!cb) return;

        if (item.type === 'file') {
            const queuedCount = executionQueue.filter(q => q.featurePath === item.path).length;
            const cached = fileScenarioCache[item.path];

            if (cached && cached.length > 0) {
                cb.checked = queuedCount === cached.length;
                cb.indeterminate = queuedCount > 0 && queuedCount < cached.length;
            } else {
                cb.checked = queuedCount > 0;
                cb.indeterminate = false;
            }
        } else if (item.children) {
            // Process children first (bottom-up)
            item.children.forEach(child => updateItem(child));

            const childCbs = item.children.map(c => treeCheckboxMap.get(c.path)).filter(Boolean);
            const checkedCount = childCbs.filter(c => c.checked && !c.indeterminate).length;
            const indeterminateCount = childCbs.filter(c => c.indeterminate).length;
            const total = childCbs.length;

            cb.checked = total > 0 && checkedCount === total;
            cb.indeterminate = !cb.checked && (checkedCount > 0 || indeterminateCount > 0);
        }
    }

    treeData.forEach(item => updateItem(item));
}

async function toggleCheckAll() {
    const allFiles = collectFiles({ type: 'directory', children: treeData });
    const allChecked = allFiles.length > 0 && allFiles.every(f => {
        const cb = treeCheckboxMap.get(f.path);
        return cb && cb.checked;
    });

    // Set all checkboxes visually first
    treeCheckboxMap.forEach(cb => {
        cb.checked = !allChecked;
        cb.indeterminate = false;
    });

    if (allChecked) {
        // Uncheck all: clear queue
        executionQueue = [];
    } else {
        // Check all: load all files and add scenarios
        await Promise.all(allFiles.map(f => addFileToQueue(f.path)));
    }

    renderQueue();
    refreshScenarioHighlights();
}

// ── Excel upload ─────────────────────────────────────────────

function updateExcelBadge(featurePath) {
    const filename = featurePath ? uploadedExcels[featurePath] : null;
    if (filename) {
        excelBadgeName.textContent = filename;
        excelBadge.style.display = 'flex';
    } else {
        excelBadge.style.display = 'none';
        excelBadgeName.textContent = '';
    }
}

async function uploadExcel(file) {
    if (!currentFeature) return;
    const formData = new FormData();
    formData.append('file', file);
    try {
        const res = await fetch(`/api/upload-excel/${encodeURIComponent(currentFeature.path)}`, {
            method: 'POST',
            body: formData,
        });
        const data = await res.json();
        if (data.error) {
            consoleLog(`[ERROR] ${data.error}`, 'console-line-error');
            return;
        }
        uploadedExcels[currentFeature.path] = data.filename;
        updateExcelBadge(currentFeature.path);
        consoleLog(`[INFO] Excel cargado: ${data.filename}`, 'console-line-info');
    } catch (err) {
        consoleLog(`[ERROR] No se pudo cargar el Excel: ${err.message}`, 'console-line-error');
    }
}

async function clearExcel(featurePath) {
    try {
        await fetch(`/api/upload-excel/${encodeURIComponent(featurePath)}`, { method: 'DELETE' });
    } catch (_) {}
    delete uploadedExcels[featurePath];
    updateExcelBadge(featurePath);
    consoleLog('[INFO] Excel cargado eliminado.', 'console-line-info');
}

// ── Feature loading ─────────────────────────────────────────

async function loadFeature(path) {
    // Save current editor content before switching
    if (currentFeature) {
        featureCache[currentFeature.path] = {
            content: editorEl.value,
            originalContent: currentFeature.originalContent,
        };
    }

    editorTitle.textContent = path;
    editorEl.value = 'Cargando...';
    editorEl.disabled = true;

    try {
        // Check cache first (for edited content)
        const cached = featureCache[path];
        let content, originalContent;

        const res = await fetch(`/api/feature/${encodeURIComponent(path)}`);
        const data = await res.json();
        if (data.error) throw new Error(data.error);

        originalContent = data.content;
        content = cached ? cached.content : data.content;

        currentFeature = { path, content, originalContent };

        editorEl.value = content;
        editorEl.disabled = false;
        btnRestore.disabled = false;
        btnLoadExcel.disabled = false;
        updateExcelBadge(path);

        syncHighlight();
        parseScenarios(content);
    } catch (err) {
        editorEl.value = `Error: ${err.message}`;
        currentFeature = null;
        syncHighlight();
    }
}

// ── Scenario parsing (UI) ──────────────────────────────────

function parseScenarios(content) {
    scenariosList.innerHTML = '';
    const scenarios = parseScenariosFromContent(content);

    // Cache scenarios for this feature
    if (currentFeature) {
        fileScenarioCache[currentFeature.path] = scenarios;
    }

    scenarios.forEach((sc) => {
        const div = document.createElement('div');
        div.className = 'scenario-item';

        const inQueue = currentFeature && isInQueue(currentFeature.path, sc.name);
        if (inQueue) div.classList.add('in-queue');

        const label = document.createElement('label');

        const tagsSpan = document.createElement('span');
        tagsSpan.className = 'scenario-tag';
        tagsSpan.textContent = sc.tags.join(' ');

        const nameSpan = document.createElement('span');
        nameSpan.className = 'scenario-name';
        nameSpan.textContent = sc.name;

        label.appendChild(tagsSpan);
        label.appendChild(nameSpan);
        div.appendChild(label);

        // Click on the row to toggle in/out of queue
        div.addEventListener('click', () => {
            if (!currentFeature) return;
            toggleScenarioInQueue(currentFeature.path, sc.name, sc.tags, sc.line);
            // Toggle visual state
            div.classList.toggle('in-queue');
            updateTreeCheckboxStates();
        });

        scenariosList.appendChild(div);
    });
}

// ── Execution Queue ─────────────────────────────────────────

function isInQueue(featurePath, scenarioName) {
    return executionQueue.some(
        q => q.featurePath === featurePath && q.scenarioName === scenarioName
    );
}

function toggleScenarioInQueue(featurePath, scenarioName, tags, line) {
    const idx = executionQueue.findIndex(
        q => q.featurePath === featurePath && q.scenarioName === scenarioName
    );

    if (idx >= 0) {
        executionQueue.splice(idx, 1);
    } else {
        // Save current editor content for this feature
        if (currentFeature && currentFeature.path === featurePath) {
            featureCache[featurePath] = {
                content: editorEl.value,
                originalContent: currentFeature.originalContent,
            };
        }
        executionQueue.push({ featurePath, scenarioName, tags: [...tags], line });
    }

    renderQueue();
}

function renderQueue() {
    const count = executionQueue.length;

    // Update counter
    queueCount.textContent = `${count} escenario${count !== 1 ? 's' : ''}`;
    queueCount.classList.toggle('empty', count === 0);

    // Update run button
    btnRun.disabled = count === 0;

    // Render list
    queueList.innerHTML = '';
    executionQueue.forEach((item, idx) => {
        const div = document.createElement('div');
        div.className = 'queue-item';

        const featureSpan = document.createElement('span');
        featureSpan.className = 'queue-item-feature';
        // Show just the filename
        const parts = item.featurePath.split('/');
        featureSpan.textContent = parts[parts.length - 1];
        featureSpan.title = item.featurePath;

        const nameSpan = document.createElement('span');
        nameSpan.className = 'queue-item-name';
        nameSpan.textContent = item.scenarioName;

        const tagsSpan = document.createElement('span');
        tagsSpan.className = 'queue-item-tags';
        tagsSpan.textContent = item.tags.join(' ');

        const removeBtn = document.createElement('button');
        removeBtn.className = 'queue-item-remove';
        removeBtn.innerHTML = '&times;';
        removeBtn.title = 'Quitar de la cola';
        removeBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            executionQueue.splice(idx, 1);
            renderQueue();
            // Update scenario panel highlight if viewing same feature
            if (currentFeature && currentFeature.path === item.featurePath) {
                refreshScenarioHighlights();
            }
            updateTreeCheckboxStates();
        });

        div.appendChild(featureSpan);
        div.appendChild(nameSpan);
        div.appendChild(tagsSpan);
        div.appendChild(removeBtn);
        queueList.appendChild(div);
    });
}

function refreshScenarioHighlights() {
    if (!currentFeature) return;
    const items = scenariosList.querySelectorAll('.scenario-item');
    items.forEach(item => {
        const name = item.querySelector('.scenario-name').textContent;
        const inQueue = isInQueue(currentFeature.path, name);
        item.classList.toggle('in-queue', inQueue);
    });
}

// ── Build feature content with selected scenarios only ──────

function buildFeatureForQueue(featurePath, scenarioNames) {
    // Get content (edited or original)
    const cached = featureCache[featurePath];
    let content;
    if (currentFeature && currentFeature.path === featurePath) {
        content = editorEl.value;
    } else if (cached) {
        content = cached.content;
    } else {
        return null; // shouldn't happen
    }

    const lines = content.split('\n');
    const selectedLines = new Set();

    // Find all scenario positions
    const allScenarios = [];
    let pendingTags = [];
    for (let i = 0; i < lines.length; i++) {
        const trimmed = lines[i].trim();
        if (trimmed.startsWith('@')) {
            pendingTags = [i];
            // Check lines above for more tags
        } else if (/^Escenario:|^Scenario:|^Esquema del Escenario:|^Scenario Outline:/i.test(trimmed)) {
            const name = trimmed.replace(/^(Escenario|Scenario|Esquema del Escenario|Scenario Outline)\s*:\s*/i, '');
            // Find tag lines above
            let tagStart = i;
            for (let j = i - 1; j >= 0; j--) {
                if (lines[j].trim().startsWith('@')) {
                    tagStart = j;
                } else {
                    break;
                }
            }
            allScenarios.push({ name, tagStart, scenarioLine: i });
        }
    }

    // Header = everything before the first scenario block
    let headerEnd = lines.length;
    if (allScenarios.length > 0) {
        headerEnd = allScenarios[0].tagStart;
    }
    for (let i = 0; i < headerEnd; i++) {
        selectedLines.add(i);
    }

    // For each selected scenario name, include it
    const selectedNames = new Set(scenarioNames);
    allScenarios.forEach((sc, idx) => {
        if (!selectedNames.has(sc.name)) return;

        const start = sc.tagStart;
        let end;
        if (idx < allScenarios.length - 1) {
            end = allScenarios[idx + 1].tagStart;
        } else {
            end = lines.length;
        }

        for (let i = start; i < end; i++) {
            selectedLines.add(i);
        }
    });

    const sorted = Array.from(selectedLines).sort((a, b) => a - b);
    return sorted.map(i => lines[i]).join('\n');
}

// ── Run tests ───────────────────────────────────────────────

async function runTests() {
    if (executionQueue.length === 0) return;

    // Save current editor content
    if (currentFeature) {
        featureCache[currentFeature.path] = {
            content: editorEl.value,
            originalContent: currentFeature.originalContent,
        };
    }

    // Group queue items by feature path
    const byFeature = {};
    executionQueue.forEach(item => {
        if (!byFeature[item.featurePath]) {
            byFeature[item.featurePath] = [];
        }
        byFeature[item.featurePath].push(item.scenarioName);
    });

    // Build features payload
    const features = [];
    for (const [path, scenarioNames] of Object.entries(byFeature)) {
        // Ensure we have the content
        if (!featureCache[path]) {
            // Fetch from server
            try {
                const res = await fetch(`/api/feature/${encodeURIComponent(path)}`);
                const data = await res.json();
                featureCache[path] = { content: data.content, originalContent: data.content };
            } catch (err) {
                consoleLog(`[ERROR] No se pudo cargar ${path}: ${err.message}`, 'console-line-error');
                return;
            }
        }

        const filteredContent = buildFeatureForQueue(path, scenarioNames);
        if (filteredContent) {
            features.push({ path, content: filteredContent });
        }
    }

    const payload = { features, tags: '' };

    consoleLog(`[INFO] Ejecutando ${executionQueue.length} escenario(s)...`, 'console-line-info');

    btnRun.disabled = true;
    btnStop.disabled = false;

    try {
        const res = await fetch('/api/run', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (data.error) throw new Error(data.error);

        currentRunId = data.run_id;
        connectSSE(data.run_id);
    } catch (err) {
        consoleLog(`[ERROR] ${err.message}`, 'console-line-error');
        btnRun.disabled = executionQueue.length === 0;
        btnStop.disabled = true;
    }
}

function connectSSE(runId) {
    if (eventSource) eventSource.close();

    eventSource = new EventSource(`/api/run/status/${runId}`);

    eventSource.onmessage = (e) => {
        const line = e.data;
        const cls = classifyLine(line);
        consoleLog(line, cls);
    };

    eventSource.addEventListener('done', () => {
        eventSource.close();
        eventSource = null;
        const finishedRunId = currentRunId;
        currentRunId = null;
        btnRun.disabled = executionQueue.length === 0;
        btnStop.disabled = true;
        consoleLog('[INFO] Ejecucion finalizada.', 'console-line-info');
        if (finishedRunId) fetchAndRenderReport(finishedRunId);
    });

    eventSource.onerror = () => {
        eventSource.close();
        eventSource = null;
        currentRunId = null;
        btnRun.disabled = executionQueue.length === 0;
        btnStop.disabled = true;
    };
}

async function stopRun() {
    if (!currentRunId) return;
    try {
        await fetch(`/api/run/stop/${currentRunId}`, { method: 'POST' });
        consoleLog('[INFO] Ejecucion detenida por el usuario.', 'console-line-info');
    } catch (err) {
        consoleLog(`[ERROR] No se pudo detener: ${err.message}`, 'console-line-error');
    }
}

// ── Console ─────────────────────────────────────────────────

function classifyLine(line) {
    if (line.startsWith('[CMD]') || line.startsWith('[DIR]')) return 'console-line-cmd';
    if (line.startsWith('[ERROR]')) return 'console-line-error';
    if (line.startsWith('[INFO]') || line.startsWith('[FIN]')) return 'console-line-info';
    if (/passed|exitosa|✓|\[OK\]/.test(line)) return 'console-line-success';
    if (/failed|fallo|error|✗|\[X\]|assert/i.test(line)) return 'console-line-error';
    return '';
}

function consoleLog(text, className) {
    const line = document.createElement('div');
    const clean = stripAnsi(text);
    line.textContent = clean;
    if (className) line.className = className;
    consoleEl.appendChild(line);
    consoleEl.scrollTop = consoleEl.scrollHeight;
}

function stripAnsi(str) {
    return str.replace(/\x1b\[[0-9;]*m/g, '');
}

// ── Report panel ─────────────────────────────────────────────

const reportPanel = $('#report-panel');
const reportContent = $('#report-content');

function escapeHtml(str) {
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
}

function renderReport(data) {
    reportData = data;

    if (!data || data.error) {
        reportContent.innerHTML = `<div class="report-empty">${escapeHtml(data?.error || 'Sin datos de reporte')}</div>`;
        reportPanel.style.display = 'flex';
        return;
    }

    const pct = data.total > 0 ? Math.round((data.passed / data.total) * 100) : 0;
    const barClass = data.failed > 0 ? 'failed' : 'passed';
    const mins = Math.floor(data.duration / 60);
    const secs = (data.duration % 60).toFixed(1);
    const durStr = mins > 0 ? `${mins}m ${secs}s` : `${secs}s`;

    // ── Failures section ──
    const failures = data.failures || [];
    let failuresHtml = '';
    if (failures.length > 0) {
        failuresHtml = failures.map(f => {
            const tags = (f.tags || []).map(t => `<span class="ft">@${escapeHtml(t)}</span>`).join(' ');
            const err = escapeHtml(f.error || '(sin mensaje de error)');
            const step = escapeHtml(f.step || '');
            return `
                <details class="failure-item">
                    <summary class="failure-summary">
                        <span class="fi-icon">[X]</span>
                        <span class="fi-name">${escapeHtml(f.scenario)}</span>
                        <span class="fi-duration">${f.duration}s</span>
                    </summary>
                    <div class="failure-body">
                        <div class="fi-feature">Feature: ${escapeHtml(f.feature)}</div>
                        ${tags ? `<div class="fi-tags">${tags}</div>` : ''}
                        ${step ? `<div class="fi-step">Paso: <code>${step}</code></div>` : ''}
                        <pre class="fi-error">${err}</pre>
                    </div>
                </details>`;
        }).join('');
    } else {
        failuresHtml = '<div class="report-empty-section">Sin fallas detectadas</div>';
    }

    // ── Passed section ──
    const passedScenarios = data.passed_scenarios || [];
    let passedHtml = '';
    if (passedScenarios.length > 0) {
        passedHtml = passedScenarios.map(s => `
            <div class="passed-item">
                <span class="pi-icon">[OK]</span>
                <span class="pi-name">${escapeHtml(s.scenario)}</span>
                <span class="pi-duration">${s.duration}s</span>
            </div>`).join('');
    } else if (data.passed > 0) {
        passedHtml = `<div class="report-empty-section">${data.passed} escenario(s) exitoso(s)</div>`;
    } else {
        passedHtml = '<div class="report-empty-section">Sin escenarios exitosos</div>';
    }

    // ── Omitted section ──
    const omittedScenarios = data.omitted_scenarios || [];
    let omittedHtml = '';
    if (omittedScenarios.length > 0) {
        omittedHtml = omittedScenarios.map(s => `
            <div class="omitted-item">
                <span class="oi-icon">[--]</span>
                <span class="oi-name">${escapeHtml(s.scenario)}</span>
                <span class="oi-feature">${escapeHtml(s.feature)}</span>
            </div>`).join('');
    } else if (data.skipped > 0) {
        omittedHtml = `<div class="report-empty-section">${data.skipped} escenario(s) omitido(s)</div>`;
    } else {
        omittedHtml = '<div class="report-empty-section">Sin escenarios omitidos</div>';
    }

    reportContent.innerHTML = `
        <div class="report-summary">
            <div class="report-stat total" data-filter="all" title="Ver resumen general">
                <div class="stat-value">${data.total}</div>
                <div class="stat-label">TOTAL</div>
            </div>
            <div class="report-stat passed" data-filter="passed" title="Ver exitosas">
                <div class="stat-value">${data.passed}</div>
                <div class="stat-label">EXITOSAS</div>
            </div>
            <div class="report-stat failed" data-filter="failed" title="Ver fallidas">
                <div class="stat-value">${data.failed}</div>
                <div class="stat-label">FALLIDAS</div>
            </div>
            <div class="report-stat skipped" data-filter="skipped" title="Ver omitidas">
                <div class="stat-value">${data.skipped}</div>
                <div class="stat-label">OMITIDAS</div>
            </div>
        </div>
        <div class="report-bar-wrap">
            <div class="report-bar">
                <div class="report-bar-fill ${barClass}" style="width:${pct}%"></div>
            </div>
            <span class="report-pct">${pct}% exitosas &nbsp;·&nbsp; ${durStr}</span>
        </div>
        <div class="report-detail" data-section="failed">
            <div class="report-section-title failed">Fallas (${failures.length})</div>
            ${failuresHtml}
        </div>
        <div class="report-detail" data-section="passed">
            <div class="report-section-title passed">Exitosas (${data.passed})</div>
            ${passedHtml}
        </div>
        <div class="report-detail" data-section="skipped">
            <div class="report-section-title skipped">Omitidas (${data.skipped})</div>
            ${omittedHtml}
        </div>
    `;

    // Attach click handlers to stat cards
    reportContent.querySelectorAll('.report-stat[data-filter]').forEach(card => {
        card.addEventListener('click', () => setReportFilter(card.dataset.filter));
    });

    // Default: show failures if any, else omitted if any, else passed
    const defaultFilter = data.failed > 0 ? 'failed' : data.skipped > 0 ? 'skipped' : 'passed';
    setReportFilter(defaultFilter);
    reportPanel.style.display = 'flex';
}

function setReportFilter(filter) {
    if (!reportData) return;
    const d = reportData;

    reportContent.querySelectorAll('.report-stat[data-filter]').forEach(c => {
        c.classList.toggle('active', c.dataset.filter === filter);
    });

    reportContent.querySelectorAll('.report-detail[data-section]').forEach(section => {
        const sec = section.dataset.section;
        let show = false;
        if (filter === 'all') {
            // TOTAL: show failed + skipped together; if neither, show passed
            if (d.failed > 0 || d.skipped > 0) {
                show = (sec === 'failed' && d.failed > 0) || (sec === 'skipped' && d.skipped > 0);
            } else {
                show = sec === 'passed';
            }
        } else {
            show = sec === filter;
        }
        section.style.display = show ? 'block' : 'none';
    });
}

async function fetchAndRenderReport(runId) {
    try {
        const res = await fetch(`/api/run/report/${runId}`);
        if (!res.ok) return;
        const data = await res.json();
        renderReport(data);
    } catch (_) {}
}

// ── Resize Handles ──────────────────────────────────────────

function initResizeHandles() {
    initResize('resize-explorer', 'explorer', 'left');
    initResize('resize-console', 'right-col', 'right');
    initResizeVertical('resize-report', 'console-panel', 'report-panel');
}

function initResize(handleId, panelId, side) {
    const handle = document.getElementById(handleId);
    const panel = document.getElementById(panelId);
    if (!handle || !panel) return;

    handle.addEventListener('mousedown', (e) => {
        e.preventDefault();
        const startX = e.clientX;
        const startWidth = panel.getBoundingClientRect().width;

        document.body.classList.add('resizing');
        handle.classList.add('active');

        function onMove(e) {
            const dx = e.clientX - startX;
            let newWidth;
            if (side === 'left') {
                newWidth = startWidth + dx;
            } else {
                newWidth = startWidth - dx;
            }
            // Clamp to min/max
            const minW = parseInt(getComputedStyle(panel).minWidth) || 150;
            newWidth = Math.max(minW, Math.min(800, newWidth));
            panel.style.width = `${newWidth}px`;
        }

        function onUp() {
            document.removeEventListener('mousemove', onMove);
            document.removeEventListener('mouseup', onUp);
            document.body.classList.remove('resizing');
            handle.classList.remove('active');
        }

        document.addEventListener('mousemove', onMove);
        document.addEventListener('mouseup', onUp);
    });
}

function initResizeVertical(handleId, topPanelId, bottomPanelId) {
    const handle = document.getElementById(handleId);
    const topPanel = document.getElementById(topPanelId);
    const bottomPanel = document.getElementById(bottomPanelId);
    if (!handle || !topPanel || !bottomPanel) return;

    handle.addEventListener('mousedown', (e) => {
        e.preventDefault();
        const startY = e.clientY;
        const startTopH = topPanel.getBoundingClientRect().height;
        const startBotH = bottomPanel.getBoundingClientRect().height;

        document.body.classList.add('resizing-v');
        handle.classList.add('active');

        function onMove(e) {
            const dy = e.clientY - startY;
            const newTopH = Math.max(80, startTopH + dy);
            const newBotH = Math.max(80, startBotH - dy);
            topPanel.style.height = `${newTopH}px`;
            topPanel.style.flex = 'none';
            bottomPanel.style.height = `${newBotH}px`;
        }

        function onUp() {
            document.removeEventListener('mousemove', onMove);
            document.removeEventListener('mouseup', onUp);
            document.body.classList.remove('resizing-v');
            handle.classList.remove('active');
        }

        document.addEventListener('mousemove', onMove);
        document.addEventListener('mouseup', onUp);
    });
}

// ── Event listeners ─────────────────────────────────────────

btnRefresh.addEventListener('click', loadTree);

btnCheckAll.addEventListener('click', toggleCheckAll);

btnRestore.addEventListener('click', async () => {
    if (!currentFeature) return;
    // Remove cache so it reloads from disk
    delete featureCache[currentFeature.path];
    delete fileScenarioCache[currentFeature.path];
    await loadFeature(currentFeature.path);
    updateTreeCheckboxStates();
    consoleLog('[INFO] Feature restaurado desde disco.', 'console-line-info');
});

btnRun.addEventListener('click', runTests);
btnStop.addEventListener('click', stopRun);

btnClear.addEventListener('click', () => {
    consoleEl.innerHTML = '';
});

btnClearQueue.addEventListener('click', () => {
    executionQueue = [];
    renderQueue();
    refreshScenarioHighlights();
    updateTreeCheckboxStates();
});

// Queue toggle (collapse/expand)
queueHeader.addEventListener('click', (e) => {
    // Don't toggle if clicking buttons
    if (e.target.closest('.queue-actions')) return;
    queueList.classList.toggle('collapsed');
    queueToggle.classList.toggle('open');
});

$('#btn-clear-report').addEventListener('click', () => {
    reportPanel.style.display = 'none';
    reportContent.innerHTML = '';
});

// Excel upload button
btnLoadExcel.addEventListener('click', () => {
    excelInput.value = '';
    excelInput.click();
});

excelInput.addEventListener('change', () => {
    const file = excelInput.files[0];
    if (file) uploadExcel(file);
});

$('#btn-clear-excel').addEventListener('click', (e) => {
    e.stopPropagation();
    if (currentFeature) clearExcel(currentFeature.path);
});

// Re-parse scenarios when editor content changes + sync highlight
let parseTimeout = null;
editorEl.addEventListener('input', () => {
    syncHighlight();
    if (currentFeature) {
        currentFeature.content = editorEl.value;
        featureCache[currentFeature.path] = {
            content: editorEl.value,
            originalContent: currentFeature.originalContent,
        };
    }
    clearTimeout(parseTimeout);
    parseTimeout = setTimeout(() => {
        if (editorEl.value && currentFeature) parseScenarios(editorEl.value);
    }, 500);
});

// Sync scroll between textarea and highlight overlay
editorEl.addEventListener('scroll', syncScroll);

// ── Theme toggle ────────────────────────────────────────────

const btnTheme = $('#btn-theme');

function applyTheme(light) {
    document.body.classList.toggle('light', light);
    btnTheme.innerHTML = light ? '&#x2600;' : '&#x263E;';  // sun / moon
    btnTheme.title = light ? 'Cambiar a tema oscuro' : 'Cambiar a tema claro';
    localStorage.setItem('theme', light ? 'light' : 'dark');
}

btnTheme.addEventListener('click', () => {
    applyTheme(!document.body.classList.contains('light'));
});

// ── Init ────────────────────────────────────────────────────

applyTheme(localStorage.getItem('theme') === 'light');
renderQueue();
loadTree();
initResizeHandles();
