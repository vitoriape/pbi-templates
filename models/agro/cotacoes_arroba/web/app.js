'use strict';
// Report web app: renders the pages described by /api/report with data from /api/data.

const $ = (selector, root = document) => root.querySelector(selector);
const esc = (value) => String(value ?? '').replace(/[&<>"']/g, (c) => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const state = {report: null, page: 0, filters: {}, data: null, request: 0};
const tooltip = $('[data-tooltip]');
const ICONS = {
  sun: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
  moon: '<svg viewBox="0 0 24 24"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>',
};

// ---------------------------------------------------------------- formatting (Power BI style, pt-BR)
function group(digits) {
  return digits.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
}

function fmt(value, pattern = '#,0') {
  if (value === null || value === undefined || Number.isNaN(value)) return '–';
  if (typeof value === 'string') {
    const date = value.match(/^(\d{4})-(\d{2})-(\d{2})/);
    return date ? `${date[3]}/${date[2]}/${date[1]}` : value;
  }
  const sections = pattern.split(';');
  let section = sections[0];
  let number = value;
  if (value < 0 && sections.length > 1) { section = sections[1]; number = Math.abs(value); }
  else if (value === 0 && sections.length > 2) section = sections[2];
  if (section.includes('%')) number *= 100;
  const match = section.match(/[#0][#0,.]*/);
  if (!match) return section;
  const spec = match[0];
  const decimals = spec.includes('.') ? spec.split('.')[1].length : 0;
  const [whole, fraction] = Math.abs(number).toFixed(decimals).split('.');
  const text = (number < 0 ? '-' : '') + (spec.includes(',') ? group(whole) : whole) + (fraction ? ',' + fraction : '');
  return section.slice(0, match.index) + text + section.slice(match.index + spec.length);
}

// Short axis labels: same prefix/suffix as the format, compact number.
function axis(value, pattern) {
  if (pattern.includes('%')) return fmt(value, '0%');
  const section = pattern.split(';')[0];
  const match = section.match(/[#0][#0,.]*/);
  const compact = new Intl.NumberFormat('pt-BR', {notation: 'compact', maximumFractionDigits: 1}).format(value);
  return match ? section.slice(0, match.index) + compact + section.slice(match.index + match[0].length) : compact;
}

function niceMax(value) {
  if (!value || value <= 0) return 1;
  const power = 10 ** Math.floor(Math.log10(value));
  return [1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10].map((f) => f * power).find((v) => v >= value);
}

const palette = (i) => state.report.theme.palette[i % state.report.theme.palette.length];

// ---------------------------------------------------------------- tooltip
function showTip(html, event) {
  tooltip.innerHTML = html;
  tooltip.hidden = false;
  const {innerWidth: w, innerHeight: h} = window;
  const box = tooltip.getBoundingClientRect();
  tooltip.style.left = `${Math.min(event.clientX + 14, w - box.width - 8)}px`;
  tooltip.style.top = `${Math.min(event.clientY + 14, h - box.height - 8)}px`;
}
const hideTip = () => { tooltip.hidden = true; };
const tipRow = (colour, name, value) => `<div><span>${colour ? `<i style="background:${colour}"></i>` : ''}${esc(name)}</span><b>${esc(value)}</b></div>`;

// ---------------------------------------------------------------- theme
function applyTheme(mode) {
  const theme = state.report.theme[mode];
  const root = document.documentElement;
  root.dataset.theme = mode;
  Object.entries(theme).forEach(([key, value]) => root.style.setProperty(`--${key.replace(/([A-Z])/g, '-$1').replace(/(\d)/, '-$1').toLowerCase()}`, value));
  const button = $('[data-theme-toggle]');
  button.innerHTML = mode === 'dark' ? ICONS.sun : ICONS.moon;
  button.title = mode === 'dark' ? 'Tema claro' : 'Tema escuro';
  try { localStorage.setItem('report-theme', mode); } catch { /* storage unavailable */ }
  if (state.data) renderPage();
}

function initialTheme() {
  const forced = new URLSearchParams(location.search).get('tema');
  if (forced === 'claro' || forced === 'escuro') return forced === 'escuro' ? 'dark' : 'light';
  try { const saved = localStorage.getItem('report-theme'); if (saved === 'light' || saved === 'dark') return saved; } catch { /* ignore */ }
  return window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

// ---------------------------------------------------------------- URL state
function readUrl() {
  const params = new URLSearchParams(location.search);
  state.page = Math.min(Math.max(0, Number(params.get('pagina')) || 0), state.report.pages.length - 1);
  state.report.filters.forEach((f) => { const v = params.get(f.id); if (v && f.options.some((o) => o.value === v)) state.filters[f.id] = v; });
}

function writeUrl() {
  const params = new URLSearchParams();
  if (state.page) params.set('pagina', state.page);
  Object.entries(state.filters).forEach(([k, v]) => params.set(k, v));
  const forced = new URLSearchParams(location.search).get('tema');
  if (forced) params.set('tema', forced);
  history.replaceState(null, '', params.toString() ? `?${params}` : location.pathname);
}

// ---------------------------------------------------------------- shell
function renderShell() {
  const r = state.report;
  document.title = r.title;
  $('[data-title]').textContent = r.title;
  $('[data-subtitle]').textContent = r.subtitle;
  $('[data-core-label]').textContent = r.coreLabel;
  $('[data-core-icon]').innerHTML = r.theme.icon;
  $('[data-pages]').innerHTML = r.pages.length > 1
    ? r.pages.map((p, i) => `<button type="button" role="tab" aria-selected="${i === state.page}" data-page-index="${i}">${esc(p.name)}</button>`).join('')
    : `<button type="button" role="tab" aria-selected="true">${esc(r.pages[0].name)}</button>`;
  renderFilters();
}

function renderFilters() {
  $('[data-filters]').innerHTML = state.report.filters.map((f) => {
    const active = state.filters[f.id];
    const chips = [`<button type="button" role="radio" aria-checked="${!active}" data-filter="${esc(f.id)}" data-value="">Todos</button>`]
      .concat(f.options.map((o) => `<button type="button" role="radio" aria-checked="${active === o.value}" data-filter="${esc(f.id)}" data-value="${esc(o.value)}">${esc(o.value)}<small>${fmt(o.count)}</small></button>`));
    return `<div class="filter"><span id="filter-${esc(f.id)}">${esc(f.label)}</span><div class="chips" role="radiogroup" aria-labelledby="filter-${esc(f.id)}">${chips.join('')}</div></div>`;
  }).join('');
  $('[data-clear]').hidden = !Object.keys(state.filters).length;
}

async function load() {
  const request = ++state.request;
  const params = new URLSearchParams({page: state.page, ...state.filters});
  $('[data-page]').classList.add('loading');
  const response = await fetch(`/api/data?${params}`);
  const data = await response.json();
  if (request !== state.request) return;
  state.data = data;
  $('[data-latest]').textContent = data.latest ? `Dados até ${fmt(data.latest)}` : 'Sem dados';
  renderPage();
}

// ---------------------------------------------------------------- page
function renderPage() {
  const main = $('[data-page]');
  const page = state.report.pages[state.page];
  const results = state.data.visuals;
  const kpis = page.visuals.filter((v) => v.kind === 'kpis');
  const cards = page.visuals.filter((v) => v.kind !== 'kpis');
  main.classList.remove('loading');
  main.innerHTML = kpis.map((v) => `<section class="kpis" data-visual="${esc(v.id)}"></section>`).join('')
    + `<section class="grid">${cards.map((v) => `<article class="card${v.span === 2 ? ' span-2' : ''}"><h2>${esc(v.title)}</h2><div class="card-body" data-visual="${esc(v.id)}"></div></article>`).join('')}</section>`;
  page.visuals.forEach((v) => draw(v, $(`[data-visual="${CSS.escape(v.id)}"]`, main), results[v.id] || []));
  // Rendered height, read by tools that capture the page.
  document.documentElement.dataset.height = String(Math.ceil($('#app').getBoundingClientRect().height));
}

function draw(visual, el, rows) {
  const renderers = {kpis: drawKpis, bars: drawBars, donut: drawDonut, timeseries: drawTimeseries, table: drawTable, progress: drawProgress, map: drawMap};
  renderers[visual.kind](el, visual.options, rows);
}

const empty = (el) => { el.innerHTML = '<div class="empty">Sem dados para os filtros selecionados</div>'; };

function drawKpis(el, o, rows) {
  const row = rows[0] || [];
  let extra = row.slice(o.items.length);
  el.innerHTML = o.items.map((item, i) => {
    let note = item.note || '';
    if (note.includes('{}')) { note = note.replace('{}', fmt(extra[0], item.note_fmt)); extra = extra.slice(1); }
    return `<div class="kpi" style="--tone:${palette(i)}"><span>${esc(item.label)}</span><b>${esc(fmt(row[i], item.fmt))}</b><small>${esc(note)}</small></div>`;
  }).join('');
}

function drawBars(el, o, rows) {
  const data = rows.filter((r) => r[1]).sort((a, b) => b[1] - a[1]).slice(0, o.top || undefined);
  if (!data.length) return empty(el);
  const max = Math.max(...data.map((r) => Math.abs(r[1])));
  el.innerHTML = `<div class="bars">${data.map((r) => `<div class="bar-row" data-tip="${esc(r[0])}|${esc(fmt(r[1], o.fmt))}"><span>${esc(r[0])}</span><div class="track"><i style="--tone:${palette(o.tone)}" data-width="${(Math.abs(r[1]) / max * 100).toFixed(1)}"></i></div><b>${esc(fmt(r[1], o.fmt))}</b></div>`).join('')}</div>`;
  requestAnimationFrame(() => el.querySelectorAll('[data-width]').forEach((i) => { i.style.width = `${i.dataset.width}%`; }));
  el.querySelectorAll('[data-tip]').forEach((row) => {
    const [name, value] = row.dataset.tip.split('|');
    row.addEventListener('mousemove', (e) => showTip(`<strong>${esc(name)}</strong>${tipRow(null, 'Valor', value)}`, e));
    row.addEventListener('mouseleave', hideTip);
  });
}

function drawDonut(el, o, rows) {
  const data = rows.filter((r) => r[1] > 0).sort((a, b) => b[1] - a[1] || String(a[0]).localeCompare(String(b[0])));
  if (!data.length) return empty(el);
  const tone = (i) => (o.colours && o.colours[data[i][0]]) || palette(i);
  const total = data.reduce((sum, r) => sum + r[1], 0);
  const radius = 70, circumference = 2 * Math.PI * radius;
  let offset = 0;
  const arcs = data.map((r, i) => {
    const length = r[1] / total * circumference;
    const arc = `<circle data-i="${i}" cx="100" cy="100" r="${radius}" fill="none" stroke="${tone(i)}" stroke-width="26" stroke-dasharray="${length.toFixed(2)} ${(circumference - length).toFixed(2)}" stroke-dashoffset="${(-offset).toFixed(2)}" transform="rotate(-90 100 100)"/>`;
    offset += length;
    return arc;
  }).join('');
  const label = fmt(total, o.fmt);
  const size = label.length > 12 ? 13 : label.length > 8 ? 15 : 18;
  el.innerHTML = `<div class="donut"><svg viewBox="0 0 200 200" class="chart" style="height:200px"><circle cx="100" cy="100" r="${radius}" fill="none" stroke="var(--track)" stroke-width="26"/>${arcs}<text x="100" y="98" text-anchor="middle" class="total" style="font-size:${size}px">${esc(label)}</text><text x="100" y="118" text-anchor="middle">${esc(o.center)}</text></svg><ul>${data.map((r, i) => `<li data-i="${i}"><i style="background:${tone(i)}"></i><span>${esc(r[0])}</span><b>${(r[1] / total * 100).toFixed(1).replace('.', ',')}%</b><small>${esc(fmt(r[1], o.fmt))}</small></li>`).join('')}</ul></div>`;
  const focus = (i, event) => {
    el.querySelectorAll('circle[data-i]').forEach((c) => c.classList.toggle('muted', i !== null && Number(c.dataset.i) !== i));
    el.querySelectorAll('li[data-i]').forEach((li) => li.classList.toggle('on', Number(li.dataset.i) === i));
    if (i === null) return hideTip();
    const r = data[i];
    showTip(`<strong>${esc(r[0])}</strong>${tipRow(tone(i), 'Valor', fmt(r[1], o.fmt))}${tipRow(null, 'Participação', `${(r[1] / total * 100).toFixed(1).replace('.', ',')}%`)}`, event);
  };
  el.querySelectorAll('[data-i]').forEach((node) => {
    node.addEventListener('mousemove', (e) => focus(Number(node.dataset.i), e));
    node.addEventListener('mouseleave', () => focus(null));
  });
}

function drawTimeseries(el, o, rows) {
  const series = o.series;
  const data = rows.filter((r) => r.slice(2).some((v) => v !== null)).sort((a, b) => a[0] - b[0]);
  if (!data.length) return empty(el);
  const width = Math.max(320, el.clientWidth || 600), height = 260;
  const left = 58, right = 10, top = 10, bottom = 26;
  const innerW = width - left - right, innerH = height - top - bottom;
  const max = niceMax(Math.max(...data.flatMap((r) => r.slice(2).filter((v) => v !== null))));
  const n = data.length, band = innerW / n;
  const y = (v) => top + innerH - (v / max) * innerH;
  const step = Math.max(1, Math.ceil(n / Math.max(1, Math.floor(innerW / 58))));
  const barIndexes = series.map((s, i) => (s.kind === 'bar' ? i : -1)).filter((i) => i >= 0);
  const parts = [];
  for (let i = 0; i <= 4; i++) {
    const value = max * i / 4;
    parts.push(`<line class="grid-line" x1="${left}" x2="${width - right}" y1="${y(value)}" y2="${y(value)}"/><text x="${left - 8}" y="${y(value) + 4}" text-anchor="end">${esc(axis(value, o.fmt))}</text>`);
  }
  const groupW = band * 0.72, barW = groupW / Math.max(1, barIndexes.length);
  barIndexes.forEach((s, slot) => data.forEach((r, i) => {
    const v = r[2 + s];
    if (v === null) return;
    const x = left + i * band + (band - groupW) / 2 + slot * barW;
    parts.push(`<rect data-col="${i}" x="${x.toFixed(1)}" y="${y(v).toFixed(1)}" width="${Math.max(1, barW - 2).toFixed(1)}" height="${(top + innerH - y(v)).toFixed(1)}" rx="3" fill="${palette(s)}"/>`);
  }));
  series.forEach((s, index) => {
    if (s.kind !== 'line') return;
    const points = data.map((r, i) => (r[2 + index] === null ? null : [left + (i + 0.5) * band, y(r[2 + index])])).filter(Boolean);
    parts.push(`<path d="${points.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join('')}" fill="none" stroke="${palette(index)}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>`);
    if (points.length <= 36) points.forEach((p) => parts.push(`<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="3.5" fill="var(--surface)" stroke="${palette(index)}" stroke-width="2"/>`));
  });
  data.forEach((r, i) => {
    if (i % step === 0) parts.push(`<text x="${(left + (i + 0.5) * band).toFixed(1)}" y="${height - 6}" text-anchor="middle">${esc(r[1])}</text>`);
  });
  parts.push(`<line class="guide" data-guide x1="0" x2="0" y1="${top}" y2="${top + innerH}" visibility="hidden"/>`);
  data.forEach((r, i) => parts.push(`<rect data-hover="${i}" x="${(left + i * band).toFixed(1)}" y="${top}" width="${band.toFixed(1)}" height="${innerH}" fill="transparent"/>`));
  const legend = series.length > 1 || series[0].kind === 'line'
    ? `<div class="legend">${series.map((s, i) => `<span><i style="background:${palette(i)}"></i>${esc(s.name)}</span>`).join('')}</div>` : '';
  el.innerHTML = `${legend}<svg class="chart" viewBox="0 0 ${width} ${height}" style="height:${height}px">${parts.join('')}</svg>`;
  const guide = $('[data-guide]', el);
  el.querySelectorAll('[data-hover]').forEach((hit) => {
    const i = Number(hit.dataset.hover);
    hit.addEventListener('mousemove', (e) => {
      const x = left + (i + 0.5) * band;
      guide.setAttribute('x1', x); guide.setAttribute('x2', x); guide.setAttribute('visibility', 'visible');
      el.querySelectorAll('rect[data-col]').forEach((b) => b.classList.toggle('muted', Number(b.dataset.col) !== i));
      showTip(`<strong>${esc(data[i][1])}</strong>${series.map((s, k) => tipRow(palette(k), s.name, fmt(data[i][2 + k], o.fmt))).join('')}`, e);
    });
    hit.addEventListener('mouseleave', () => {
      guide.setAttribute('visibility', 'hidden');
      el.querySelectorAll('rect[data-col]').forEach((b) => b.classList.remove('muted'));
      hideTip();
    });
  });
}

function drawTable(el, o, rows) {
  const g = o.groups.length;
  const data = rows.filter((r) => r[g] !== null).sort((a, b) => b[g] - a[g]).slice(0, o.top || undefined);
  if (!data.length) return empty(el);
  const max = Math.max(...data.map((r) => r[g])) || 1;
  const head = o.groups.map((c) => `<th>${esc(c.label)}</th>`).join('') + o.values.map((c) => `<th class="num">${esc(c.label)}</th>`).join('');
  const body = data.map((r) => `<tr>${r.slice(0, g).map((v) => `<td>${esc(v)}</td>`).join('')}${o.values.map((c, i) => {
    const v = r[g + i];
    return i === 0 ? `<td class="num lead" style="--p:${(v / max * 100).toFixed(1)}%">${esc(fmt(v, c.fmt))}</td>` : `<td class="num">${esc(fmt(v, c.fmt))}</td>`;
  }).join('')}</tr>`).join('');
  el.innerHTML = `<div class="table-wrap"><table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div>`;
}

function drawProgress(el, o, rows) {
  const row = rows[0] || [];
  el.innerHTML = `<div class="progress">${o.items.map((item, i) => {
    const value = row[2 * i], target = row[2 * i + 1];
    const ratio = value !== null && target ? value / target : null;
    return `<div class="progress-row"><span>${esc(item.label)}</span><b>${esc(fmt(ratio, '0.0%'))}</b><div class="track"><i style="--tone:${palette(i)}" data-width="${Math.min(ratio || 0, 1) * 100}"></i></div><small>${esc(fmt(value, item.fmt))} de ${esc(fmt(target, item.fmt))}</small></div>`;
  }).join('')}</div>`;
  requestAnimationFrame(() => el.querySelectorAll('[data-width]').forEach((i) => { i.style.width = `${i.dataset.width}%`; }));
}

function drawMap(el, o, rows) {
  if (!rows.length) return empty(el);
  const width = Math.max(320, el.clientWidth || 600), height = 280, pad = 14;
  const xs = rows.map((r) => r[0]), ys = rows.map((r) => r[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const k = Math.min((width - 2 * pad) / ((x1 - x0) || 1), (height - 2 * pad) / ((y1 - y0) || 1));
  const offsetX = (width - (x1 - x0) * k) / 2, offsetY = (height - (y1 - y0) * k) / 2;
  const radius = Math.max(3, Math.min(8, k * 0.000045));
  const colours = o.colours;
  const dots = rows.map((r, i) => `<circle data-i="${i}" cx="${(offsetX + (r[0] - x0) * k).toFixed(1)}" cy="${(height - offsetY - (r[1] - y0) * k).toFixed(1)}" r="${radius.toFixed(1)}" fill="${colours[r[2]] || 'var(--text-3)'}"/>`).join('');
  el.innerHTML = `<div class="legend">${Object.entries(colours).map(([name, c]) => `<span><i style="background:${c}"></i>${esc(name)}</span>`).join('')}</div><svg class="chart" viewBox="0 0 ${width} ${height}" style="height:${height}px">${dots}</svg>`;
  el.querySelectorAll('circle[data-i]').forEach((dot) => {
    const r = rows[Number(dot.dataset.i)];
    dot.addEventListener('mousemove', (e) => showTip(`<strong>${esc(r[3])}</strong>${tipRow(colours[r[2]], 'Situação', r[2])}`, e));
    dot.addEventListener('mouseleave', hideTip);
  });
}

// ---------------------------------------------------------------- events
document.addEventListener('click', (event) => {
  const target = event.target.closest('button');
  if (!target) return;
  if (target.dataset.pageIndex !== undefined) {
    state.page = Number(target.dataset.pageIndex);
    document.querySelectorAll('[data-page-index]').forEach((b) => b.setAttribute('aria-selected', String(b === target)));
    writeUrl(); load();
  } else if (target.dataset.filter !== undefined) {
    if (target.dataset.value) state.filters[target.dataset.filter] = target.dataset.value;
    else delete state.filters[target.dataset.filter];
    renderFilters(); writeUrl(); load();
  } else if (target.hasAttribute('data-clear')) {
    state.filters = {};
    renderFilters(); writeUrl(); load();
  } else if (target.hasAttribute('data-theme-toggle')) {
    applyTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
  }
});

let resizeTimer;
window.addEventListener('resize', () => { clearTimeout(resizeTimer); resizeTimer = setTimeout(() => state.data && renderPage(), 150); });

(async function start() {
  state.report = await (await fetch('/api/report')).json();
  readUrl();
  renderShell();
  applyTheme(initialTheme());
  await load();
}());
