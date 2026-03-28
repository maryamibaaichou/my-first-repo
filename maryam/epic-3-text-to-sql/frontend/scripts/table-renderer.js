/**
 * table-renderer.js — E3-M3: Subtasks 147-150
 * Fixed: no inline <script> tags, uses window globals safely
 */
const PAGE_SZ = 15;
const COL_MAP = {
  totalfare:'cell-fare', fare:'cell-fare', price:'cell-fare',
  avg_fare:'cell-fare', min_fare:'cell-fare', cost:'cell-fare',
  total_spliced_fare:'cell-fare', direct_fare:'cell-fare', savings:'cell-fare',
  startingairport:'cell-airport', destinationairport:'cell-airport',
  origin:'cell-airport', destination:'cell-airport', connect_via:'cell-airport',
  segmentsairlinename:'cell-airline', airline:'cell-airline',
  airline_leg1:'cell-airline', airline_leg2:'cell-airline',
  flightdate:'cell-time', searchdate:'cell-time',
  segmentsdeparturetimeraw:'cell-time', segmentsarrivaltimeraw:'cell-time',
  isnonstop:'cell-stops'
};

// Store table data globally (no inline scripts)
if (!window._tableRegistry) window._tableRegistry = {};

function getCls(c) { return COL_MAP[c.toLowerCase()] || ''; }

function fmtCell(col, val) {
  if (val === null || val === undefined || val === '') return '<span style="color:var(--faint)">—</span>';
  const c = col.toLowerCase();
  if (['totalfare','fare','price','cost','avg_fare','min_fare','total_spliced_fare','direct_fare','savings'].includes(c)) {
    const n = parseFloat(val); if (!isNaN(n)) return `$${n.toFixed(2)}`;
  }
  if (c === 'isnonstop') {
    const ns = val === true || val === 'true' || val === 1 || val === '1';
    return ns ? '<span class="stops-nonstop">NON-STOP</span>' : '<span class="stops-stop">STOP</span>';
  }
  if (c === 'layover_minutes') {
    const m = parseInt(val);
    if (!isNaN(m)) { const h = Math.floor(m/60), r = m%60; return h > 0 ? `${h}h ${r}m` : `${r}m`; }
  }
  if (['totaltraveldistance','distance'].includes(c)) {
    const n = parseFloat(val); if (!isNaN(n)) return `${n.toLocaleString()} mi`;
  }
  return escH(String(val));
}

function fmtHdr(col) {
  return col.replace(/([A-Z])/g, ' $1').replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()).trim();
}

function changePage(tid, dir) {
  const reg  = window._tableRegistry[tid];
  if (!reg) return;
  const { rows, cols } = reg;
  const info = document.getElementById(`${tid}-pi`);
  const prev = document.getElementById(`${tid}-pv`);
  const next = document.getElementById(`${tid}-nx`);
  if (!info) return;
  const total = Math.ceil(rows.length / PAGE_SZ);
  let cur = parseInt(info.dataset.page);
  cur = Math.max(1, Math.min(cur + dir, total));
  info.textContent = `${cur} / ${total}`;
  info.dataset.page = cur;
  prev.disabled = cur === 1;
  next.disabled  = cur === total;
  const tbody = document.getElementById(`${tid}-body`);
  if (tbody) {
    const sl = rows.slice((cur-1)*PAGE_SZ, cur*PAGE_SZ);
    tbody.innerHTML = sl.map(row =>
      `<tr>${cols.map(c => `<td class="${getCls(c)}">${fmtCell(c, row[c] ?? null)}</td>`).join('')}</tr>`
    ).join('');
  }
}

function renderResultsTable(rows, cols, tid) {
  if (!rows || !rows.length) return `<div style="padding:16px;text-align:center;color:var(--faint);font-family:var(--mono);font-size:12px;">No results.</div>`;

  // Store data in global registry instead of inline script
  window._tableRegistry[tid] = { rows, cols };

  const total   = Math.ceil(rows.length / PAGE_SZ);
  const thead   = `<tr>${cols.map(c => `<th>${escH(fmtHdr(c))}</th>`).join('')}</tr>`;
  const first   = rows.slice(0, PAGE_SZ).map(row =>
    `<tr>${cols.map(c => `<td class="${getCls(c)}">${fmtCell(c, row[c] ?? null)}</td>`).join('')}</tr>`
  ).join('');

  const pag = total > 1 ? `
    <div class="pagination">
      <button class="page-btn" id="${tid}-pv" disabled onclick="changePage('${tid}',-1)">←</button>
      <span class="page-info" id="${tid}-pi" data-page="1">1 / ${total}</span>
      <button class="page-btn" id="${tid}-nx" ${total<=1?'disabled':''} onclick="changePage('${tid}',1)">→</button>
    </div>` : '';

  return `
    <div class="results-wrap">
      <div class="results-header">
        <div class="results-meta">
          <span>RESULTS</span>
          <span class="row-badge">${rows.length.toLocaleString()} rows</span>
        </div>
        <span class="col-badge">${cols.length} cols</span>
      </div>
      <div class="table-scroll">
        <table class="results-table">
          <thead>${thead}</thead>
          <tbody id="${tid}-body">${first}</tbody>
        </table>
      </div>
      ${pag}
    </div>
  `;
}

function escH(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
