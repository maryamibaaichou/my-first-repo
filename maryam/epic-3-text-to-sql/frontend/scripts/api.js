/**
 * api.js — Backend communication (E3-M1 Subtask 143)
 */
const BACKEND_URL = 'http://192.168.33.128:8000';

async function checkBackendHealth() {
  try {
    const r = await fetch(`${BACKEND_URL}/api/v1/health`, { signal: AbortSignal.timeout(5000) });
    return r.ok;
  } catch { return false; }
}

async function sendTextToHQL(userQuery, targetTables, dbName = 'aviation') {
  const r = await fetch(`${BACKEND_URL}/api/v1/text_to_hql`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ db_name: dbName, target_tables: targetTables, user_query: userQuery })
  });
  if (!r.ok) { const t = await r.text(); throw new Error(`Backend error ${r.status}: ${t}`); }
  return await r.json();
}

function exportToCSV(rows, cols, filename = 'skyquery-export.csv') {
  const header = cols.join(',');
  const body   = rows.map(r => cols.map(c => {
    const v = String(r[c] ?? '');
    return v.includes(',') || v.includes('"') ? `"${v.replace(/"/g,'""')}"` : v;
  }).join(','));
  const blob = new Blob([[header,...body].join('\n')], { type:'text/csv' });
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement('a');
  a.href=url; a.download=filename; a.click();
  URL.revokeObjectURL(url);
}
