/**
 * chat.js — Main controller + cursor + loader
 * E3-M1: Subtasks 140-143
 */

let isLoading    = false;
let msgCounter   = 0;
let totalQueries = 0;
let totalFixes   = 0;
let lastRows     = [];
let lastCols     = [];

// ── CURSOR ───────────────────────────────────────────────────────
(function initCursor() {
  const cursor = document.getElementById('cursor');
  const trail  = document.getElementById('cursor-trail');
  if (!cursor || !trail) return;
  let tx = 0, ty = 0;
  document.addEventListener('mousemove', e => {
    cursor.style.left = e.clientX + 'px';
    cursor.style.top  = e.clientY + 'px';
    setTimeout(() => {
      trail.style.left = e.clientX + 'px';
      trail.style.top  = e.clientY + 'px';
    }, 80);
  });
})();

// ── LOADER ───────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', runLoader);

async function runLoader() {
  const plane  = document.getElementById('loader-plane');
  const line   = document.querySelector('.loader-line');
  const status = document.getElementById('loader-text');
  const loader = document.getElementById('loader');
  const app    = document.getElementById('app');

  const steps = [
    { pct: 10, msg: 'Initializing flight systems...',  ms: 280 },
    { pct: 28, msg: 'Connecting to backend...',        ms: 350 },
    { pct: 48, msg: 'Loading aviation schema...',      ms: 300 },
    { pct: 65, msg: 'Calibrating Claude AI...',        ms: 280 },
    { pct: 82, msg: 'Configuring SQL engine...',       ms: 250 },
    { pct: 95, msg: 'Preparing terminal...',           ms: 200 },
    { pct: 100, msg: 'Ready for departure.',           ms: 150 },
  ];

  for (const s of steps) {
    line.style.transform  = `scaleX(${s.pct/100})`;
    plane.style.left      = `calc(${s.pct}% - 10px)`;
    status.textContent    = s.msg;
    await sleep(s.ms);
  }

  await sleep(300);
  loader.classList.add('hidden');
  app.classList.add('visible');
  initApp();
}

function initApp() {
  initHealth();
  initInput();
  updateTableLabel();
}

// ── HEALTH ───────────────────────────────────────────────────────
function initHealth() {
  updateStatus('checking');
  checkBackendHealth().then(ok => updateStatus(ok ? 'online' : 'offline'));
  setInterval(async () => updateStatus(await checkBackendHealth() ? 'online' : 'offline'), 30000);
}

function updateStatus(s) {
  const pip  = document.getElementById('status-pip');
  const text = document.getElementById('status-text');
  if (!pip || !text) return;
  pip.className  = `status-pip${s==='online'?' online':s==='offline'?' offline':''}`;
  text.textContent = s==='online' ? 'Backend online' : s==='offline' ? 'Backend offline' : 'Connecting...';
}

// ── INPUT ─────────────────────────────────────────────────────────
function initInput() {
  const inp = document.getElementById('query-input');
  if (!inp) return;
  inp.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend(); }
  });
  inp.addEventListener('input', () => {
    autoResize(inp);
    const cc = document.getElementById('char-count');
    if (cc) cc.textContent = inp.value.length > 0 ? inp.value.length + 'ch' : '';
  });
}

// ── CHIPS ─────────────────────────────────────────────────────────
function toggleChip(el) { el.classList.toggle('active'); updateTableLabel(); }

function getActiveTables() {
  return Array.from(document.querySelectorAll('.nav-chip.active')).map(c=>c.dataset.table).filter(Boolean);
}

function updateTableLabel() {
  // no dedicated label element needed
}

// ── FIRE / SUGGESTIONS ────────────────────────────────────────────
function fireQuery(text) {
  const inp = document.getElementById('query-input');
  if (!inp) return;
  inp.value = text; autoResize(inp); handleSend();
}

// ── CLEAR ─────────────────────────────────────────────────────────
function clearChat() {
  document.querySelectorAll('#chat-area .message, #chat-area .typing').forEach(e=>e.remove());
  if (!document.getElementById('welcome')) location.reload();
  hideExport();
}

// ── EXPORT ────────────────────────────────────────────────────────
function exportLastResult() { if (lastRows.length) exportToCSV(lastRows, lastCols); }
function showExport() { const b=document.getElementById('export-btn'); if(b) b.style.display='flex'; }
function hideExport() { const b=document.getElementById('export-btn'); if(b) b.style.display='none'; }

// ── SEND ──────────────────────────────────────────────────────────
function handleSend() {
  const inp   = document.getElementById('query-input');
  const query = inp.value.trim();
  if (!query || isLoading) return;

  const tables = getActiveTables();
  if (!tables.length) { toast('Select at least one table in the header'); return; }

  const welcome = document.getElementById('welcome');
  if (welcome) welcome.remove();

  appendUser(query);
  addLog(query);
  inp.value = ''; inp.style.height = 'auto';
  const cc = document.getElementById('char-count'); if(cc) cc.textContent='';

  execute(query, tables);
}

async function execute(query, tables) {
  isLoading = true;
  document.getElementById('send-btn').disabled = true;
  const tid = showTyping();

  try {
    const t0   = Date.now();
    const data = await sendTextToHQL(query, tables);
    const ms   = Date.now() - t0;
    removeTyping(tid);
    appendAI(data, ms);
  } catch (err) {
    removeTyping(tid);
    appendError(err.message);
  }

  isLoading = false;
  document.getElementById('send-btn').disabled = false;
  scrollBot();
}

// ── USER MSG ──────────────────────────────────────────────────────
function appendUser(text) {
  const chat = document.getElementById('chat-area');
  const d = document.createElement('div');
  d.className = 'message user';
  d.innerHTML = `<div class="avatar user-av">U</div><div class="bubble">${esc(text)}</div>`;
  chat.appendChild(d); scrollBot();
}

// ── AI MSG ────────────────────────────────────────────────────────
function appendAI(data, elapsed) {
  msgCounter++;
  totalQueries++;
  const sqlId=`sql-${msgCounter}`, tblId=`tbl-${msgCounter}`, chrId=`chr-${msgCounter}`, mapId=`map-${msgCounter}`;

  const sql  = data.generated_hql || data.sql || data.hql || '';
  const rows = data.rows || data.data || data.results || [];
  const cols = data.columns || data.cols || (rows.length ? Object.keys(rows[0]) : []);
  const fixes= data.correction_attempts || 0;

  if (fixes) totalFixes += fixes;
  if (rows.length) { lastRows=rows; lastCols=cols; showExport(); }

  const {hasAirportCodes} = detectGeoColumns(cols);
  const showMap = hasAirportCodes && rows.length > 0;

  let html = '';
  if (sql)         html += renderSQLBlock(sql, sqlId);
  if (rows.length) html += renderResultsTable(rows, cols, tblId);
  if (rows.length) { const ch = renderAutoChart(rows, cols, chrId); if(ch) html+=ch; }
  if (!sql && !rows.length) html += `<p style="color:var(--faint);font-size:12px;font-family:var(--mono);">No data returned.</p>`;
  if (showMap) html += `<div class="map-wrap"><div class="map-header"><span>Route Map</span><span>${rows.length} routes</span></div><div id="${mapId}" style="height:280px;"></div></div>`;

  const badges = [];
  if (elapsed) badges.push(`<span class="badge-ms">⚡ ${elapsed}ms</span>`);
  if (fixes)   badges.push(`<span class="badge-fix">⟳ ${fixes} fix${fixes>1?'es':''}</span>`);
  if (rows.length) badges.push(`<span class="badge-rows">${rows.length.toLocaleString()} rows</span>`);
  if (badges.length) html += `<div class="msg-footer">${badges.join('')}</div>`;

  const chat = document.getElementById('chat-area');
  const d    = document.createElement('div');
  d.className = 'message ai';
  d.innerHTML = `<div class="avatar ai-av">✦</div><div class="bubble">${html}</div>`;
  chat.appendChild(d);

  if (showMap) setTimeout(()=>tryRenderMap(rows,cols,mapId),120);
  // Init chart AFTER DOM insertion
  setTimeout(()=>initChartById(chrId), 50);
  updateStats(elapsed);
  scrollBot();
}

// ── ERROR ─────────────────────────────────────────────────────────
function appendError(msg) {
  totalQueries++;
  const chat = document.getElementById('chat-area');
  const d = document.createElement('div');
  d.className = 'message ai';
  d.innerHTML = `
    <div class="avatar ai-av">✦</div>
    <div class="bubble">
      <p style="color:var(--muted);font-size:12px;font-family:var(--sans);margin-bottom:8px;">I encountered an issue processing your request.</p>
      <div class="error-block">${esc(msg)}</div>
    </div>
  `;
  chat.appendChild(d); scrollBot();
}

// ── TYPING ────────────────────────────────────────────────────────
function showTyping() {
  const id = `t-${Date.now()}`;
  const chat = document.getElementById('chat-area');
  const d = document.createElement('div');
  d.className='typing'; d.id=id;
  d.innerHTML = `
    <div class="avatar ai-av">✦</div>
    <div class="typing-bubble">
      <div class="typing-dots"><span></span><span></span><span></span></div>
      <div class="typing-label">Generating SQL · Querying database...</div>
    </div>
  `;
  chat.appendChild(d); scrollBot(); return id;
}
function removeTyping(id) { const e=document.getElementById(id); if(e) e.remove(); }

// ── FLIGHT LOG ────────────────────────────────────────────────────
function addLog(q) {
  const log = document.getElementById('flight-log');
  if (!log) return;
  const empty = log.querySelector('.log-empty'); if(empty) empty.remove();
  const now = new Date(); const t = now.getHours()+':'+String(now.getMinutes()).padStart(2,'0');
  const item = document.createElement('div');
  item.className = 'log-entry';
  item.innerHTML = `<div class="log-q">${esc(q)}</div><div class="log-t">${t}</div>`;
  item.onclick = () => fireQuery(q);
  log.insertBefore(item, log.firstChild);
  if (log.children.length > 15) log.removeChild(log.lastChild);
}

// ── STATS ─────────────────────────────────────────────────────────
const latencies = [];
function updateStats(ms) {
  if (ms) { latencies.push(ms); if(latencies.length>20) latencies.shift(); }
  const avg = latencies.length ? Math.round(latencies.reduce((a,b)=>a+b,0)/latencies.length) : null;

  const sq = document.getElementById('s-queries'); if(sq) sq.textContent = totalQueries;
  const sl = document.getElementById('s-latency'); if(sl) sl.textContent = avg ? avg+'ms' : '—';
  const sr = document.getElementById('s-rows');    if(sr) sr.textContent = lastRows.length || '—';
  const sc = document.getElementById('s-corrections'); if(sc) sc.textContent = totalFixes;

  const lb = document.getElementById('latency-badge'); if(lb && avg) lb.textContent = avg+'ms';
  const qb = document.getElementById('query-count-badge'); if(qb) qb.textContent = totalQueries + (totalQueries===1?' query':' queries');
}

// ── TOAST ─────────────────────────────────────────────────────────
function toast(msg) {
  const t = document.createElement('div');
  t.className='toast'; t.textContent=msg;
  document.body.appendChild(t);
  setTimeout(()=>t.remove(),3000);
}

// ── UTILS ─────────────────────────────────────────────────────────
function scrollBot() { const c=document.getElementById('chat-area'); if(c) setTimeout(()=>{c.scrollTop=c.scrollHeight;},80); }
function autoResize(el) { el.style.height='auto'; el.style.height=Math.min(el.scrollHeight,120)+'px'; }
function sleep(ms) { return new Promise(r=>setTimeout(r,ms)); }
function esc(s) { return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
