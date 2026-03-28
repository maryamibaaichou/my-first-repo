/**
 * sql-renderer.js — E3-M2: Subtasks 144, 145, 146
 */
const KW=['SELECT','FROM','WHERE','GROUP BY','ORDER BY','HAVING','JOIN','LEFT JOIN',
  'RIGHT JOIN','INNER JOIN','ON','AS','AND','OR','NOT','IN','LIKE','BETWEEN','IS',
  'NULL','LIMIT','OFFSET','UNION','ALL','DISTINCT','WITH','BY','ASC','DESC','CASE',
  'WHEN','THEN','ELSE','END','INSERT','INTO','VALUES','CREATE','TABLE','VIEW'];
const FN=['COUNT','SUM','AVG','MIN','MAX','ROUND','CONCAT','SPLIT','COALESCE',
  'TRIM','UPPER','LOWER','LENGTH','SUBSTR','TO_DATE','DATE_FORMAT','DATEDIFF','CAST','IF'];

function highlightSQL(sql) {
  let h = escH(sql);
  KW.forEach(k=>{h=h.replace(new RegExp(`(?<![\\w])${k}(?![\\w])`,'gi'),m=>`<span class="kw">${m}</span>`);});
  FN.forEach(f=>{h=h.replace(new RegExp(`(?<![\\w])${f}(?![\\w])`,'gi'),m=>`<span class="fn">${m}</span>`);});
  h=h.replace(/'([^']*)'/g,`<span class="str">'$1'</span>`);
  h=h.replace(/\b(\d+\.?\d*)\b/g,`<span class="num">$1</span>`);
  h=h.replace(/--.*/g,m=>`<span class="cm">${m}</span>`);
  return h;
}

function renderSQLBlock(sql, id) {
  return `
    <div class="sql-block" id="${id}">
      <div class="sql-header">
        <span class="sql-badge">
          <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>
          HiveQL
        </span>
        <div class="sql-actions">
          <button class="sql-btn" onclick="toggleSQL('${id}')" id="${id}-tb">collapse</button>
          <button class="sql-btn" onclick="copySQL('${id}',this)">copy</button>
        </div>
      </div>
      <pre class="sql-code" id="${id}-code">${highlightSQL(sql)}</pre>
    </div>`;
}

function toggleSQL(id) {
  const b=document.getElementById(id), t=document.getElementById(`${id}-tb`);
  if(!b||!t) return;
  b.classList.toggle('sql-collapsed');
  t.textContent=b.classList.contains('sql-collapsed')?'expand':'collapse';
}

async function copySQL(id, btn) {
  const el=document.getElementById(`${id}-code`);
  if(!el) return;
  try { await navigator.clipboard.writeText(el.textContent); btn.textContent='copied ✓'; setTimeout(()=>btn.textContent='copy',2000); }
  catch { btn.textContent='failed'; setTimeout(()=>btn.textContent='copy',2000); }
}

function escH(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
