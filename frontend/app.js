const API = '';  // same origin

// ===== TAB SWITCHING =====
function switchTab(tab) {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
    document.getElementById(`tab-${tab}`).classList.add('active');
    document.getElementById(`pane-${tab}`).classList.add('active');
    if (tab === 'history') loadHistory();
    if (tab === 'admin') loadAdmin();
}

// ===== STATUS DOT =====
function setStatus(state, text) {
    const dot = document.getElementById('status-dot');
    const status = document.getElementById('status-text');
    dot.className = 'status-dot ' + state;
    status.textContent = text;
}

// ===== MARKDOWN PARSER (minimal) =====
function parseMarkdown(md) {
    return md
        .replace(/^## (.+)$/gm, '<h2>$1</h2>')
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.+?)\*/g, '<em>$1</em>')
        .replace(/^- (.+)$/gm, '<li>$1</li>')
        .replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>')
        .replace(/\n\n/g, '</p><p>')
        .replace(/^(?!<[hul])/gm, '')
        .split('\n')
        .map(line => line.trim())
        .filter(line => line)
        .map(line => (line.startsWith('<') ? line : `<p>${line}</p>`))
        .join('');
}

// ===== RING ANIMATION =====
function animateRing(id, value) {
    const ring = document.getElementById(id);
    if (!ring) return;
    const circumference = 2 * Math.PI * 42; // ~264
    const offset = circumference - (value / 100) * circumference;
    ring.style.strokeDashoffset = offset;
}

// ===== BAR ANIMATION =====
function animateBar(id, value) {
    const bar = document.getElementById(id);
    if (bar) bar.style.width = `${value}%`;
}

// ===== SCORE TAG =====
function setScoreTag(id, label) {
    const el = document.getElementById(id);
    if (!el) return;
    el.textContent = label;
    el.className = 'score-tag';
    if (label.toLowerCase().includes('high')) el.classList.add('high');
    else if (label.toLowerCase().includes('medium')) el.classList.add('medium');
    else if (label.toLowerCase().includes('low')) el.classList.add('low');
}

// ===== RENDER SCORES =====
function renderScores(scores) {
    // Confidence ring
    document.getElementById('val-confidence').textContent = scores.confidence;
    animateRing('ring-confidence', scores.confidence);
    setScoreTag('tag-confidence', scores.confidence_label);

    // Risk bar
    document.getElementById('val-risk').textContent = scores.risk;
    animateBar('bar-risk', scores.risk);
    const legalEl = document.getElementById('detail-legal');
    if (legalEl) legalEl.textContent = scores.legal_flag ? '⚠ Legal risk detected' : 'No legal risks detected';

    // Bias bar
    document.getElementById('val-bias').textContent = scores.bias;
    animateBar('bar-bias', scores.bias);
    const biasEl = document.getElementById('detail-bias');
    if (biasEl) {
        biasEl.textContent = scores.bias_flags && scores.bias_flags.length
            ? `Flags: ${scores.bias_flags.join(', ')}`
            : 'No bias detected';
    }

    // Factual bar
    document.getElementById('val-factual').textContent = scores.factual;
    animateBar('bar-factual', scores.factual);
}

// ===== RENDER SOURCES =====
function renderSources(sources) {
    const list = document.getElementById('sources-list');
    list.innerHTML = '';
    if (!sources || sources.length === 0) {
        list.innerHTML = '<li style="border-left-color:var(--text-muted)">No sources retrieved.</li>';
        return;
    }
    sources.forEach((src, i) => {
        const li = document.createElement('li');
        li.textContent = `[${i + 1}] ${src}`;
        list.appendChild(li);
    });
}

// ===== ASK QUESTION =====
async function askQuestion() {
    const questionInput = document.getElementById('question-input');
    const question = questionInput.value.trim();
    if (!question) {
        questionInput.focus();
        return;
    }

    // UI: loading state
    const btn = document.getElementById('ask-btn');
    const btnText = document.getElementById('ask-btn-text');
    const spinner = document.getElementById('btn-spinner');
    btn.disabled = true;
    btnText.classList.add('hidden');
    spinner.classList.remove('hidden');
    setStatus('loading', 'Processing…');

    // Hide previous response
    const responseCard = document.getElementById('response-card');
    responseCard.classList.add('hidden');

    try {
        const res = await fetch(`${API}/api/ask`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question }),
        });

        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || `HTTP ${res.status}`);
        }

        const data = await res.json();

        // Render response
        const responseBody = document.getElementById('response-body');
        responseBody.innerHTML = parseMarkdown(data.answer);
        document.getElementById('response-time').textContent = new Date().toLocaleTimeString();
        responseCard.classList.remove('hidden');
        responseCard.classList.add('fade-in');

        // Render scores (slight delay for ring animation to look good)
        setTimeout(() => renderScores(data.scores), 100);

        // Render sources
        renderSources(data.sources);

        setStatus('', 'Ready');
    } catch (err) {
        setStatus('error', 'Error');
        const responseCard = document.getElementById('response-card');
        document.getElementById('response-body').innerHTML =
            `<p style="color:var(--red)">⚠ Error: ${err.message}</p>
       <p style="color:var(--text-muted);font-size:0.85rem">Make sure your GEMINI_API_KEY is set in <code>.env</code> and the backend is running.</p>`;
        responseCard.classList.remove('hidden');
    } finally {
        btn.disabled = false;
        btnText.classList.remove('hidden');
        spinner.classList.add('hidden');
    }
}

// ===== LOAD HISTORY =====
async function loadHistory() {
    const container = document.getElementById('history-list');
    container.innerHTML = '<p class="empty-state">Loading…</p>';
    try {
        const res = await fetch(`${API}/api/history`);
        const data = await res.json();
        if (!data.history || data.history.length === 0) {
            container.innerHTML = '<p class="empty-state">No queries yet. Ask something!</p>';
            return;
        }
        container.innerHTML = '';
        data.history.forEach(item => {
            const el = document.createElement('div');
            el.className = 'history-item fade-in';
            el.innerHTML = `
        <div class="history-question">${escapeHtml(item.question)}</div>
        <div class="history-time">${new Date(item.created_at).toLocaleString()}</div>
        <div class="history-answer">${escapeHtml(item.answer)}</div>
        <div class="history-chips">
          <span class="chip chip-conf">Confidence: ${item.confidence}</span>
          <span class="chip chip-risk">Risk: ${item.risk}</span>
          <span class="chip chip-bias">Bias: ${item.bias}</span>
        </div>
      `;
            container.appendChild(el);
        });
    } catch (err) {
        container.innerHTML = `<p class="empty-state" style="color:var(--red)">Failed to load history: ${err.message}</p>`;
    }
}

// ===== LOAD ADMIN =====
async function loadAdmin() {
    try {
        const res = await fetch(`${API}/api/admin/stats`);
        const data = await res.json();
        document.querySelector('#stat-total .stat-value').textContent = data.total_queries;
        document.querySelector('#stat-confidence .stat-value').textContent = data.avg_confidence;
        document.querySelector('#stat-risk .stat-value').textContent = data.avg_risk;
        document.querySelector('#stat-flagged .stat-value').textContent = data.flagged_risk_count;
    } catch (err) {
        console.error('Stats error:', err);
    }

    try {
        const res = await fetch(`${API}/api/admin/logs`);
        const data = await res.json();
        const logEl = document.getElementById('audit-log');
        if (!data.logs || data.logs.length === 0) {
            logEl.innerHTML = '<p class="empty-state">No audit logs yet.</p>';
            return;
        }
        logEl.innerHTML = '';
        data.logs.forEach(log => {
            let detail = '';
            try {
                const parsed = JSON.parse(log.details);
                detail = Object.entries(parsed)
                    .map(([k, v]) => `${k}=${v}`)
                    .join('  ·  ');
            } catch { detail = log.details; }
            const el = document.createElement('div');
            el.className = 'audit-entry';
            el.innerHTML = `
        <span class="audit-type">${escapeHtml(log.event_type)}</span>
        <span class="audit-detail">${escapeHtml(detail)}</span>
        <span class="audit-ts">${new Date(log.timestamp).toLocaleTimeString()}</span>
      `;
            logEl.appendChild(el);
        });
    } catch (err) {
        console.error('Logs error:', err);
    }
}

// ===== UTILS =====
function escapeHtml(text) {
    return String(text)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
}

// Allow Enter+Ctrl or Enter+Shift to submit
document.addEventListener('DOMContentLoaded', () => {
    const ta = document.getElementById('question-input');
    if (ta) {
        ta.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
                e.preventDefault();
                askQuestion();
            }
        });
    }
});
