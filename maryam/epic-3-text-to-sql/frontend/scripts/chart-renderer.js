/**
 * chart-renderer.js — Auto chart generation
 * Fixed: uses createElement('script') so charts actually render
 */
function detectChart(cols, rows) {
  if (!rows || rows.length < 2 || cols.length < 2) return { ok: false };
  const nums = [], cats = [];
  cols.forEach(col => {
    const s = rows.slice(0, 10).map(r => r[col]).filter(v => v != null);
    const n = s.filter(v => !isNaN(parseFloat(v))).length;
    (n >= s.length * 0.8 ? nums : cats).push(col);
  });
  if (!cats.length || !nums.length) return { ok: false };
  const pL = ['airline','origin','destination','startingairport','destinationairport','airport','route','city','income_tier'];
  const pV = ['avg_fare','totalfare','fare','price','count','flight_count','savings'];
  const labelCol = cats.find(c => pL.includes(c.toLowerCase())) || cats[0];
  const valueCol = nums.find(c => pV.includes(c.toLowerCase())) || nums[0];
  const ll = labelCol.toLowerCase();
  let type = rows.length <= 6 ? 'doughnut' : 'bar';
  if (ll.includes('date') || ll.includes('month')) type = 'line';
  return { ok: true, labelCol, valueCol, type };
}

function fmtL(col) {
  return col.replace(/_/g, ' ').replace(/([A-Z])/g, ' $1').replace(/\b\w/g, c => c.toUpperCase()).trim();
}

function renderAutoChart(rows, cols, cid) {
  const { ok, labelCol, valueCol, type } = detectChart(cols, rows);
  if (!ok) return '';
  const canvasId = `${cid}-cv`;
  const isFare = valueCol.toLowerCase().includes('fare') || valueCol.toLowerCase().includes('price') || valueCol.toLowerCase().includes('cost');

  // Store chart data globally so the deferred script can access it
  const dataKey = `_chartData_${cid}`;
  window[dataKey] = {
    display: rows.slice(0, 12),
    labelCol, valueCol, type, isFare, canvasId
  };

  return `
    <div class="chart-wrap" id="${cid}">
      <div class="chart-header">
        <span class="chart-title">${fmtL(valueCol)} by ${fmtL(labelCol)}</span>
        <span class="chart-tag">${type}</span>
      </div>
      <div class="chart-body" style="height:220px">
        <canvas id="${canvasId}"></canvas>
      </div>
    </div>
  `;
}

// Call this AFTER the HTML has been inserted into the DOM
function initChartById(cid) {
  const dataKey = `_chartData_${cid}`;
  const d = window[dataKey];
  if (!d || typeof Chart === 'undefined') return;

  const ctx = document.getElementById(d.canvasId);
  if (!ctx) return;

  const labels = d.display.map(r => String(r[d.labelCol] ?? ''));
  const values = d.display.map(r => parseFloat(r[d.valueCol]) || 0);

  const BCS = [
    'rgba(11,31,58,0.8)','rgba(196,146,42,0.8)','rgba(107,99,88,0.7)',
    'rgba(11,31,58,0.5)','rgba(196,146,42,0.5)','rgba(107,99,88,0.5)',
    'rgba(11,31,58,0.3)','rgba(196,146,42,0.3)'
  ];

  new Chart(ctx, {
    type: d.type,
    data: {
      labels,
      datasets: [{
        label: fmtL(d.valueCol),
        data: values,
        backgroundColor: (d.type === 'bar' || d.type === 'line') ? 'rgba(11,31,58,0.08)' : BCS.slice(0, values.length),
        borderColor: (d.type === 'bar' || d.type === 'line') ? '#0B1F3A' : BCS.map(c => c.replace(/[\d.]+\)$/, '1)')).slice(0, values.length),
        borderWidth: 1.5,
        borderRadius: d.type === 'bar' ? 2 : 0,
        fill: d.type === 'line',
        tension: 0.3,
        pointBackgroundColor: '#C4922A',
        pointRadius: 4,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: d.type !== 'bar' && d.type !== 'line',
          labels: { color: '#6B6358', font: { family: 'IBM Plex Mono', size: 11 }, boxWidth: 12 }
        },
        tooltip: {
          backgroundColor: '#0B1F3A',
          titleColor: '#F8F5EE',
          bodyColor: 'rgba(255,255,255,0.6)',
          borderColor: 'rgba(255,255,255,0.1)',
          borderWidth: 1,
          callbacks: {
            label: ctx => {
              const v = ctx.parsed.y ?? ctx.parsed;
              return d.isFare ? ` $${Number(v).toFixed(2)}` : ` ${Number(v).toLocaleString()}`;
            }
          }
        }
      },
      ...(d.type === 'bar' || d.type === 'line' ? {
        scales: {
          x: { ticks: { color: '#B8B0A2', font: { family: 'IBM Plex Mono', size: 10 }, maxRotation: 35 }, grid: { color: 'rgba(221,216,204,0.5)' } },
          y: { ticks: { color: '#B8B0A2', font: { family: 'IBM Plex Mono', size: 10 }, callback: v => d.isFare ? '$' + Number(v).toFixed(0) : Number(v).toLocaleString() }, grid: { color: 'rgba(221,216,204,0.5)' } }
        }
      } : {})
    }
  });
}
