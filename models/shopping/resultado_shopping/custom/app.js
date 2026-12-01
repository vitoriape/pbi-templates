'use strict';
// Custom report: renders the pages described by /api/report with data from /api/data.
// Three frames share the same visuals: "operacional" (banner + band, dense flat sections),
// "resultado" (executive header and cards) and "lateral" (side panel with the filters).

const $ = (selector, root = document) => root.querySelector(selector);
const esc = (value) => String(value ?? '').replace(/[&<>"']/g, (c) => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const state = {report: null, page: 0, filters: {}, data: null, request: 0, maps: []};
const tooltip = $('[data-tooltip]');
const LEAFLET = 'https://unpkg.com/leaflet@1.9.4/dist/';
const svg = (paths) => `<svg viewBox="0 0 24 24" aria-hidden="true">${paths}</svg>`;
const ICONS = {
  sun: svg('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>'),
  moon: svg('<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>'),
  grid: svg('<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>'),
  check: svg('<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>'),
  percent: svg('<path d="M19 5 5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/>'),
  money: svg('<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="3"/><path d="M6 10v4M18 10v4"/>'),
  trend: svg('<path d="m3 17 6-6 4 4 8-8"/><path d="M15 7h6v6"/>'),
  map: svg('<path d="m9 4-6 2v14l6-2 6 2 6-2V4l-6 2-6-2z"/><path d="M9 4v14M15 6v14"/>'),
  users: svg('<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.4"/><path d="M15.5 14.2c3 .2 5.5 2.6 5.5 5.8"/>'),
  calendar: svg('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'),
  filter: svg('<path d="M3 5h18l-7 8v6l-4 2v-8z"/>'),
};

// ---------------------------------------------------------------- formatting (Power BI style, pt-BR)
const group = (digits) => digits.replace(/\B(?=(\d{3})+(?!\d))/g, '.');

// Values of a million or more are reduced (R$ 9,4 mi, 1,2 bi) unless `full` is set (tooltips, popups).
function fmt(value, pattern = '#,0', full = false) {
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
  if (!full && !section.includes('%') && Math.abs(number) >= 1e6) {
    const [size, unit] = Math.abs(number) >= 1e9 ? [1e9, 'bi'] : [1e6, 'mi'];
    const scaled = Math.abs(number) / size;
    const digits = scaled >= 100 ? 0 : 1;
    const reduced = scaled.toFixed(digits).replace('.', ',').replace(/,0$/, '');
    return section.slice(0, match.index) + (number < 0 ? '-' : '') + `${reduced} ${unit}` + section.slice(match.index + spec.length);
  }
  const decimals = spec.includes('.') ? spec.split('.')[1].length : 0;
  const [whole, fraction] = Math.abs(number).toFixed(decimals).split('.');
  const text = (number < 0 ? '-' : '') + (spec.includes(',') ? group(whole) : whole) + (fraction ? ',' + fraction : '');
  return section.slice(0, match.index) + text + section.slice(match.index + spec.length);
}

// Short labels for axes and data labels: same prefix/suffix as the format, compact number.
function short(value, pattern) {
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
const layout = () => state.report.layout;

// ---------------------------------------------------------------- tooltip
function showTip(html, event) {
  tooltip.innerHTML = html;
  tooltip.hidden = false;
  const box = tooltip.getBoundingClientRect();
  tooltip.style.left = `${Math.min(event.clientX + 14, innerWidth - box.width - 8)}px`;
  tooltip.style.top = `${Math.min(event.clientY + 14, innerHeight - box.height - 8)}px`;
}
const hideTip = () => { tooltip.hidden = true; };
const tipRow = (colour, name, value) => `<div><span>${colour ? `<i style="background:${colour}"></i>` : ''}${esc(name)}</span><b>${esc(value)}</b></div>`;

// ---------------------------------------------------------------- theme
const cssName = (key) => `--${key.replace(/([A-Z])/g, '-$1').replace(/(\d)/, '-$1').toLowerCase()}`;

function loadFont(family) {
  if (!family || document.querySelector('link[data-font]')) return;
  const link = document.createElement('link');
  link.rel = 'stylesheet';
  link.dataset.font = family;
  link.href = `https://fonts.googleapis.com/css2?family=${family.replace(/ /g, '+')}:wght@400;500;600;700&display=swap`;
  document.head.append(link);
  document.documentElement.style.setProperty('--font', `"${family}", "Segoe UI Variable Text", "Segoe UI", system-ui, Arial, sans-serif`);
}

function applyTheme(mode) {
  const root = document.documentElement;
  root.dataset.theme = mode;
  Object.entries(state.report.theme[mode]).forEach(([key, value]) => root.style.setProperty(cssName(key), value));
  Object.entries(state.report.theme.chrome).forEach(([key, value]) => root.style.setProperty(cssName(key), value));
  document.querySelectorAll('[data-theme-toggle]').forEach((button) => {
    button.innerHTML = mode === 'dark' ? ICONS.sun : ICONS.moon;
    button.title = mode === 'dark' ? 'Tema claro' : 'Tema escuro';
  });
  try { localStorage.setItem(`report-theme-${state.report.layout}`, mode); } catch { /* storage unavailable */ }
  if (state.data) renderPage();
}

function initialTheme() {
  const forced = new URLSearchParams(location.search).get('tema');
  if (forced === 'claro' || forced === 'escuro') return forced === 'escuro' ? 'dark' : 'light';
  try {
    const saved = localStorage.getItem(`report-theme-${state.report.layout}`);
    if (saved === 'light' || saved === 'dark') return saved;
  } catch { /* ignore */ }
  if (state.report.layout === 'resultado') return 'dark';
  return matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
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

// ---------------------------------------------------------------- frame
function tabsMarkup() {
  const pages = state.report.pages;
  if (pages.length < 2) return '';
  return `<nav class="tabs" role="tablist" aria-label="Páginas">${pages.map((p, i) => `<button type="button" role="tab" aria-selected="${i === state.page}" data-page-index="${i}">${esc(p.name)}</button>`).join('')}</nav>`;
}

function filtersMarkup() {
  return state.report.filters.map((f) => `<label class="filter"><span>${esc(f.label)}</span><select data-filter="${esc(f.id)}">
      <option value="">Todos</option>${f.options.map((o) => `<option value="${esc(o.value)}"${state.filters[f.id] === o.value ? ' selected' : ''}>${esc(o.value)} (${fmt(o.count)})</option>`).join('')}
    </select></label>`).join('');
}

const clearButton = () => `<button type="button" class="clear" data-clear hidden>${ICONS.filter}Limpar filtros</button>`;
const themeButton = () => '<button type="button" class="icon-button" data-theme-toggle aria-label="Alternar tema claro ou escuro"></button>';

function renderFrame() {
  const r = state.report;
  const icon = `<span class="core-icon">${svg(r.theme.icon)}</span>`;
  const heading = `<div class="heading"><small>${esc(r.kicker || r.coreLabel)}</small><h1>${esc(r.title)}</h1><p>${esc(r.subtitle)}</p></div>`;
  const stamp = '<span class="stamp" data-latest></span>';
  const app = $('#app');
  document.body.className = `layout-${r.layout}`;
  document.title = r.title;
  if (r.layout === 'operacional') {
    app.innerHTML = `<header class="banner">${icon}${heading}<div class="banner-side">${stamp}${themeButton()}</div></header>
      <div class="band">${tabsMarkup()}<div class="filters">${filtersMarkup()}${clearButton()}</div></div>
      <main class="canvas" data-page aria-live="polite"></main>`;
  } else if (r.layout === 'resultado') {
    app.innerHTML = `<header class="hero">${icon}${heading}<div class="hero-side"><div class="filters">${filtersMarkup()}${clearButton()}</div>
      <div class="hero-meta">${stamp}${themeButton()}</div></div></header>
      ${tabsMarkup()}<main class="canvas" data-page aria-live="polite"></main>`;
  } else {
    app.innerHTML = `<aside class="side">${icon}${heading}<div class="filters">${filtersMarkup()}${clearButton()}</div>
      <div class="side-foot">${stamp}${themeButton()}</div></aside>
      <div class="content">${tabsMarkup()}<main class="canvas" data-page aria-live="polite"></main></div>`;
  }
  updateClear();
}

const updateClear = () => { const b = $('[data-clear]'); if (b) b.hidden = !Object.keys(state.filters).length; };

async function load() {
  const request = ++state.request;
  const params = new URLSearchParams({page: state.page, ...state.filters});
  $('[data-page]').classList.add('loading');
  const data = await (await fetch(`/api/data?${params}`)).json();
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
  state.maps.forEach((m) => m.remove());
  state.maps = [];
  const kpis = page.visuals.filter((v) => v.kind === 'kpis');
  const cards = page.visuals.filter((v) => v.kind !== 'kpis');
  main.classList.remove('loading');
  main.innerHTML = kpis.map((v) => `<section class="kpis" data-visual="${esc(v.id)}"></section>`).join('')
    + `<section class="grid">${cards.map((v) => (v.kind === 'section'
      ? `<header class="story-step span-2"><h2>${esc(v.title)}</h2>${v.options.subtitle ? `<p>${esc(v.options.subtitle)}</p>` : ''}</header>`
      : `<article class="card kind-${v.kind}${v.span === 2 ? ' span-2' : ''}"><h2>${esc(v.title)}</h2><div class="card-body" data-visual="${esc(v.id)}"></div></article>`)).join('')}</section>`;
  page.visuals.forEach((v) => draw(v, $(`[data-visual="${CSS.escape(v.id)}"]`, main), results[v.id] || [],
    (state.data.extras || {})[v.id] || []));
  // Rendered height, read by tools that capture the page.
  requestAnimationFrame(() => { document.documentElement.dataset.height = String(Math.ceil($('#app').getBoundingClientRect().height)); });
}

function draw(visual, el, rows, extra = []) {
  const renderers = {kpis: drawKpis, bars: drawBars, donut: drawDonut, timeseries: drawTimeseries, table: drawTable, progress: drawProgress,
    map: drawMap, bullet: drawBullet, insights: drawInsights, section: () => {}};
  if (!el) return;
  renderers[visual.kind](el, visual.options, rows, extra);
}

const empty = (el) => { el.innerHTML = '<div class="empty">Sem dados para os filtros selecionados</div>'; };

// KPI cards: value, note and an element - a sparkline or mini columns of the monthly trend (with the change against
// the previous month) or a bar for ratios. extra: rows of (KPI index, month key, value).
function drawKpis(el, o, rows, extra = []) {
  const row = rows[0] || [];
  let notes = row.slice(o.items.length);
  const showIcons = layout() !== 'operacional';
  const series = (i) => extra.filter((r) => r[0] === i && r[2] !== null).sort((a, b) => a[1] - b[1]).map((r) => r[2]);
  el.innerHTML = o.items.map((item, i) => {
    let note = item.note || '';
    if (note.includes('{}')) { note = note.replace('{}', fmt(notes[0], item.note_fmt)); notes = notes.slice(1); }
    const icon = showIcons && item.icon && ICONS[item.icon] ? `<span class="kpi-icon">${ICONS[item.icon]}</span>` : '';
    const values = series(i);
    let element = '', badge = '';
    if ((item.chart === 'spark' || item.chart === 'columns') && values.length > 1) {
      element = item.chart === 'spark' ? sparkline(values, i) : columns(values);
      const [prev, last] = values.slice(-2);
      // Only trends of the value itself (sparklines) get a change badge; columns show monthly activity.
      if (prev && item.chart === 'spark') {
        const change = (last - prev) / Math.abs(prev);
        badge = `<em class="delta ${change >= 0 ? 'up' : 'down'}" title="Último mês contra o anterior">${change >= 0 ? '▲' : '▼'} ${fmt(Math.abs(change), '0.0%')}</em>`;
      }
    } else if (item.chart === 'bar' && typeof row[i] === 'number') {
      element = `<div class="kpi-bar"><i data-width="${(Math.max(0, Math.min(row[i], 1)) * 100).toFixed(1)}"></i></div>`;
    }
    const full = typeof row[i] === 'number' ? fmt(row[i], item.fmt, true) : '';
    return `<div class="kpi${element ? ` has-${item.chart}` : ''}" style="--tone:${palette(i)}"><div class="kpi-head">${icon}<span title="${esc(item.label)}">${esc(item.label)}</span></div>`
      + `<div class="kpi-value"><b data-i="${i}" title="${esc(full)}">${esc(fmt(row[i], item.fmt))}</b>${badge}</div><small>${esc(note)}</small>${element}</div>`;
  }).join('');
  requestAnimationFrame(() => el.querySelectorAll('[data-width]').forEach((bar) => { bar.style.width = `${bar.dataset.width}%`; }));
  // Still too wide for its card: the compact form (R$ 292,77 stays, R$ 13 mil-level values shrink).
  el.querySelectorAll('b[data-i]').forEach((b) => {
    const value = row[Number(b.dataset.i)], item = o.items[Number(b.dataset.i)];
    if (typeof value === 'number' && b.scrollWidth > b.clientWidth + 1 && !item.fmt.includes('%')) b.textContent = short(value, item.fmt);
  });
}

function sparkline(values, index) {
  const width = 200, height = 40, max = Math.max(...values), min = Math.min(...values), span = (max - min) || 1;
  const points = values.map((v, i) => [i / (values.length - 1) * width, height - 4 - (v - min) / span * (height - 8)]);
  const line = points.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join('');
  const id = `spark-${index}-${Math.random().toString(36).slice(2, 7)}`;
  const [lx, ly] = points[points.length - 1];
  return `<svg class="kpi-chart" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" aria-hidden="true">
    <defs><linearGradient id="${id}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--tone)" stop-opacity=".28"/><stop offset="1" stop-color="var(--tone)" stop-opacity="0"/></linearGradient></defs>
    <path d="${line}L${width} ${height}L0 ${height}Z" fill="url(#${id})"/><path d="${line}" fill="none" stroke="var(--tone)" stroke-width="2" vector-effect="non-scaling-stroke"/>
    <circle cx="${lx.toFixed(1)}" cy="${ly.toFixed(1)}" r="3" fill="var(--tone)" vector-effect="non-scaling-stroke"/></svg>`;
}

function columns(values) {
  const recent = values.slice(-12), width = 200, height = 40, max = Math.max(...recent) || 1, band = width / recent.length;
  return `<svg class="kpi-chart" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" aria-hidden="true">${recent.map((v, i) =>
    `<rect x="${(i * band + band * 0.18).toFixed(1)}" y="${(height - v / max * height).toFixed(1)}" width="${(band * 0.64).toFixed(1)}" height="${(v / max * height).toFixed(1)}" rx="1.5" fill="var(--tone)" opacity="${i === recent.length - 1 ? 1 : 0.45}"/>`).join('')}</svg>`;
}

function hover(el, selector, html) {
  el.querySelectorAll(selector).forEach((node, i) => {
    node.addEventListener('mousemove', (e) => showTip(html(node, i), e));
    node.addEventListener('mouseleave', hideTip);
  });
}

function drawBars(el, o, rows) {
  if (o.diverging) return drawDiverging(el, o, rows);
  const byLabel = (a, b) => String(a[0]).localeCompare(String(b[0]), 'pt-BR', {numeric: true});
  const data = rows.filter((r) => r[1]).sort((a, b) => (o.order === 'label' ? byLabel(a, b) : b[1] - a[1])).slice(0, o.top || undefined);
  if (!data.length) return empty(el);
  const max = Math.max(...data.map((r) => Math.abs(r[1])));
  el.innerHTML = `<div class="bars">${data.map((r) => `<div class="bar-row"><span title="${esc(r[0])}">${esc(r[0])}</span><div class="track"><i style="--tone:${palette(o.tone)}" data-width="${(Math.abs(r[1]) / max * 100).toFixed(1)}"></i></div><b>${esc(fmt(r[1], o.fmt))}</b></div>`).join('')}</div>`;
  requestAnimationFrame(() => el.querySelectorAll('[data-width]').forEach((i) => { i.style.width = `${i.dataset.width}%`; }));
  hover(el, '.bar-row', (_, i) => `<strong>${esc(data[i][0])}</strong>${tipRow(palette(o.tone), 'Valor', fmt(data[i][1], o.fmt, true))}`);
}

function drawDonut(el, o, rows) {
  const data = rows.filter((r) => r[1] > 0).sort((a, b) => b[1] - a[1] || String(a[0]).localeCompare(String(b[0])));
  if (!data.length) return empty(el);
  const tone = (i) => (o.colours && o.colours[data[i][0]]) || palette(i);
  const total = data.reduce((sum, r) => sum + r[1], 0);
  const radius = 72, circumference = 2 * Math.PI * radius;
  let offset = 0;
  const arcs = data.map((r, i) => {
    const length = r[1] / total * circumference;
    const arc = `<circle data-i="${i}" cx="100" cy="100" r="${radius}" fill="none" stroke="${tone(i)}" stroke-width="28" stroke-dasharray="${length.toFixed(2)} ${(circumference - length).toFixed(2)}" stroke-dashoffset="${(-offset).toFixed(2)}" transform="rotate(-90 100 100)"/>`;
    offset += length;
    return arc;
  }).join('');
  const label = fmt(total, o.fmt);
  const size = label.length > 12 ? 15 : label.length > 8 ? 18 : 22;
  const pct = (v) => `${(v / total * 100).toFixed(1).replace('.', ',')}%`;
  el.innerHTML = `<div class="donut"><svg viewBox="0 0 200 200" class="chart donut-chart"><circle cx="100" cy="100" r="${radius}" fill="none" stroke="var(--track)" stroke-width="28"/>${arcs}<text x="100" y="99" text-anchor="middle" class="total" style="font-size:${size}px">${esc(label)}</text><text x="100" y="121" text-anchor="middle">${esc(o.center)}</text></svg><ul>${data.map((r, i) => `<li data-i="${i}"><i style="background:${tone(i)}"></i><span>${esc(r[0])}</span><b>${pct(r[1])}</b><small>${esc(fmt(r[1], o.fmt))}</small></li>`).join('')}</ul></div>`;
  const focus = (i, event) => {
    el.querySelectorAll('circle[data-i]').forEach((c) => c.classList.toggle('muted', i !== null && Number(c.dataset.i) !== i));
    el.querySelectorAll('li[data-i]').forEach((li) => li.classList.toggle('on', Number(li.dataset.i) === i));
    if (i === null) return hideTip();
    showTip(`<strong>${esc(data[i][0])}</strong>${tipRow(tone(i), 'Valor', fmt(data[i][1], o.fmt, true))}${tipRow(null, 'Participação', pct(data[i][1]))}`, event);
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
  const width = Math.max(320, el.clientWidth || 600), height = 290;
  const left = 64, right = 12, top = 22, bottom = 30;
  const innerW = width - left - right, innerH = height - top - bottom;
  const max = niceMax(Math.max(...data.flatMap((r) => r.slice(2).filter((v) => v !== null))));
  const n = data.length, band = innerW / n;
  const y = (v) => top + innerH - (v / max) * innerH;
  const step = Math.max(1, Math.ceil(n / Math.max(1, Math.floor(innerW / 64))));
  const barIndexes = series.map((s, i) => (s.kind === 'bar' ? i : -1)).filter((i) => i >= 0);
  const labels = layout() === 'operacional' && barIndexes.length === 1 && band >= 26;
  const parts = [];
  for (let i = 0; i <= 4; i++) {
    const value = max * i / 4;
    parts.push(`<line class="grid-line" x1="${left}" x2="${width - right}" y1="${y(value)}" y2="${y(value)}"/><text x="${left - 10}" y="${y(value) + 4}" text-anchor="end">${esc(short(value, o.fmt))}</text>`);
  }
  const groupW = band * 0.72, barW = groupW / Math.max(1, barIndexes.length);
  barIndexes.forEach((s, slot) => data.forEach((r, i) => {
    const v = r[2 + s];
    if (v === null) return;
    const x = left + i * band + (band - groupW) / 2 + slot * barW;
    parts.push(`<rect data-col="${i}" x="${x.toFixed(1)}" y="${y(v).toFixed(1)}" width="${Math.max(1, barW - 2).toFixed(1)}" height="${(top + innerH - y(v)).toFixed(1)}" rx="3" fill="${palette(s)}"/>`);
    if (labels) parts.push(`<text class="data-label" x="${(x + barW / 2).toFixed(1)}" y="${(y(v) - 6).toFixed(1)}" text-anchor="middle">${esc(short(v, o.fmt))}</text>`);
  }));
  series.forEach((s, index) => {
    if (s.kind !== 'line') return;
    const points = data.map((r, i) => (r[2 + index] === null ? null : [left + (i + 0.5) * band, y(r[2 + index])])).filter(Boolean);
    parts.push(`<path d="${points.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join('')}" fill="none" stroke="${palette(index)}" stroke-width="2.75" stroke-linejoin="round" stroke-linecap="round"/>`);
    if (points.length <= 36) points.forEach((p) => parts.push(`<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="4" fill="var(--surface)" stroke="${palette(index)}" stroke-width="2.25"/>`));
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
      showTip(`<strong>${esc(data[i][1])}</strong>${series.map((s, k) => tipRow(palette(k), s.name, fmt(data[i][2 + k], o.fmt, true))).join('')}`, e);
    });
    hit.addEventListener('mouseleave', () => {
      guide.setAttribute('visibility', 'hidden');
      el.querySelectorAll('rect[data-col]').forEach((b) => b.classList.remove('muted'));
      hideTip();
    });
  });
}

// Page narrative: rows of (order, values...). The first insight is the headline; tone marks on target or attention.
function drawInsights(el, o, rows) {
  const byOrder = new Map(rows.map((r) => [r[0], r.slice(1)]));
  const items = o.items.map((item, i) => {
    const values = byOrder.get(i) || [];
    const named = Object.fromEntries(item.values.map((v, k) => [v.name, values[k]]));
    if (item.values.some((v, k) => values[k] === null || values[k] === undefined)) return null;
    const html = esc(item.text).replace(/\{(\w+)\}/g, (_, name) => {
      const spec = item.values.find((v) => v.name === name);
      return spec ? `<b>${esc(spec.fmt ? fmt(named[name], spec.fmt) : named[name])}</b>` : '';
    });
    let tone = 'neutral';
    if (item.tone) {
      const [name, op, threshold] = item.tone;
      const ok = op === '>=' ? named[name] >= threshold : named[name] <= threshold;
      tone = ok ? 'good' : 'attention';
    }
    return {html, tone};
  }).filter(Boolean);
  if (!items.length) return empty(el);
  const mark = {good: '✔', attention: '!', neutral: '•'};
  const [headline, ...rest] = items;
  el.innerHTML = `<div class="insights"><p class="headline tone-${headline.tone}"><i>${mark[headline.tone]}</i><span>${headline.html}</span></p>`
    + `<ul>${rest.map((it) => `<li class="tone-${it.tone}"><i>${mark[it.tone]}</i><span>${it.html}</span></li>`).join('')}</ul></div>`;
}

// Value against target per category: rows of (label, value, target).
function drawBullet(el, o, rows) {
  const data = rows.filter((r) => r[1] !== null);
  if (!data.length) return empty(el);
  const higher = o.better !== 'lower';
  data.sort((a, b) => (higher ? b[1] - a[1] : a[1] - b[1]));
  const max = Math.max(...data.map((r) => Math.max(r[1] || 0, r[2] || 0))) * 1.08 || 1;
  el.innerHTML = `<div class="legend"><span><i style="background:var(--good)"></i>Na meta</span><span><i style="background:var(--attention)"></i>Fora da meta</span><span><i class="target-key"></i>${esc(o.target_label)}</span></div>`
    + `<div class="bullets">${data.map((r) => {
      const ok = r[2] === null ? true : (higher ? r[1] >= r[2] : r[1] <= r[2]);
      const target = r[2] === null ? '' : `<em style="left:${(r[2] / max * 100).toFixed(1)}%"></em>`;
      return `<div class="bullet-row" data-tip="${esc(r[0])}"><span title="${esc(r[0])}">${esc(r[0])}</span><div class="bullet-track"><i class="${ok ? 'good' : 'attention'}" data-width="${(r[1] / max * 100).toFixed(1)}"></i>${target}</div>`
        + `<b>${esc(fmt(r[1], o.fmt))}</b><small>${r[2] === null ? '' : `${esc(o.target_label.toLowerCase())} ${esc(fmt(r[2], o.fmt))}`}</small></div>`;
    }).join('')}</div>`;
  requestAnimationFrame(() => el.querySelectorAll('[data-width]').forEach((i) => { i.style.width = `${i.dataset.width}%`; }));
  hover(el, '.bullet-row', (_, i) => `<strong>${esc(data[i][0])}</strong>${tipRow(null, 'Realizado', fmt(data[i][1], o.fmt, true))}${data[i][2] === null ? '' : tipRow(null, o.target_label, fmt(data[i][2], o.fmt, true))}`);
}

// Values that can be negative (growth): bars from a centre line, green up, red down.
function drawDiverging(el, o, rows) {
  const data = rows.filter((r) => r[1] !== null).sort((a, b) => b[1] - a[1]);
  if (!data.length) return empty(el);
  const max = Math.max(...data.map((r) => Math.abs(r[1]))) || 1;
  el.innerHTML = `<div class="bars diverging">${data.map((r) => {
    const w = Math.abs(r[1]) / max * 50;
    const style = r[1] >= 0 ? `left:50%;width:${w.toFixed(1)}%` : `left:${(50 - w).toFixed(1)}%;width:${w.toFixed(1)}%`;
    return `<div class="bar-row"><span title="${esc(r[0])}">${esc(r[0])}</span><div class="track centre"><i class="${r[1] >= 0 ? 'good' : 'attention'}" style="${style}"></i></div><b class="${r[1] >= 0 ? 'up' : 'down'}">${esc(fmt(r[1], o.fmt))}</b></div>`;
  }).join('')}</div>`;
  hover(el, '.bar-row', (_, i) => `<strong>${esc(data[i][0])}</strong>${tipRow(null, 'Variação', fmt(data[i][1], o.fmt, true))}`);
}

function drawTable(el, o, rows) {
  const g = o.groups.length;
  const direction = o.order === 'asc' ? 1 : -1;
  const byLabel = (a, b) => String(a[0]).localeCompare(String(b[0]), 'pt-BR', {numeric: true}) || b[g] - a[g];
  const data = rows.filter((r) => r[g] !== null).sort((a, b) => (o.order === 'label' ? byLabel(a, b) : direction * (a[g] - b[g])))
    .slice(0, o.top || undefined);
  if (!data.length) return empty(el);
  const max = Math.max(...data.map((r) => r[g])) || 1;
  const head = o.groups.map((c) => `<th>${esc(c.label)}</th>`).join('') + o.values.map((c) => `<th class="num">${esc(c.label)}</th>`).join('');
  const body = data.map((r) => `<tr>${r.slice(0, g).map((v) => `<td>${esc(fmt(v))}</td>`).join('')}${o.values.map((c, i) => {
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

// ---------------------------------------------------------------- map (Leaflet, loaded on demand)
let leaflet;
function loadLeaflet() {
  if (window.L) return Promise.resolve(window.L);
  leaflet ||= new Promise((resolve, reject) => {
    const css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = `${LEAFLET}leaflet.css`;
    document.head.append(css);
    const script = document.createElement('script');
    script.src = `${LEAFLET}leaflet.js`;
    script.onload = () => resolve(window.L);
    script.onerror = reject;
    document.head.append(script);
  });
  return leaflet;
}

// rows: (longitude, latitude, category, label, polygon JSON [[lat, lon], ...], details JSON [[label, value, format], ...], layer)
// Layer "lotes" is coloured by status and follows the filters; other layers (common areas, the municipal subdivision
// layer) are reference shapes, drawn outlined. The view fits the lots.
const LAYER_NAMES = {areas: 'Áreas comuns', referencia: 'Loteamentos do município'};

function drawMap(el, o, rows) {
  const lots = rows.filter((r) => (r[6] || 'lotes') === 'lotes');
  if (!lots.length) return empty(el);
  el.innerHTML = '<div class="map" role="region" aria-label="Mapa de lotes"></div>';
  const box = $('.map', el);
  loadLeaflet().then((L) => {
    if (!box.isConnected) return;
    const map = L.map(box, {scrollWheelZoom: false});
    state.maps.push(map);
    const satellite = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
      {maxZoom: 21, maxNativeZoom: 19, attribution: 'Imagens &copy; Esri'});
    const streets = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom: 21, maxNativeZoom: 19,
      attribution: '&copy; OpenStreetMap'});
    (o.base === 'streets' ? streets : satellite).addTo(map);
    const details = (json) => (json ? JSON.parse(json) : []).filter(([, v]) => v !== null && v !== '')
      .map(([k, v, f]) => `<br>${esc(k)}: <b>${esc(f ? fmt(v, f, true) : fmt(v))}</b>`).join('');
    const groups = {};
    const add = (key, layer) => (groups[key] ||= L.layerGroup()).addLayer(layer);
    const sizes = rows.map((r) => r[7]).filter((v) => typeof v === 'number');
    const maxSize = sizes.length ? Math.max(...sizes) : 0;
    rows.forEach(([lon, lat, category, label, polygon, info, layerName, size]) => {
      const kind = layerName || 'lotes';
      const shape = polygon ? JSON.parse(polygon) : null;
      const popup = `<strong>${esc(label)}</strong><br>${esc(category)}${details(info)}`;
      if (kind === 'lotes') {
        const colour = o.colours[category] || palette(0);
        const layer = shape ? L.polygon(shape, {color: '#ffffff', weight: 1, fillColor: colour, fillOpacity: 0.7})
          : L.circleMarker([lat, lon], {radius: maxSize && typeof size === 'number' ? 6 + 18 * Math.sqrt(size / maxSize) : 6,
            color: '#ffffff', weight: 1.5, fillColor: colour, fillOpacity: 0.75});
        layer.bindPopup(popup);
        layer.on('mouseover', () => layer.setStyle({fillOpacity: 0.95}));
        layer.on('mouseout', () => layer.setStyle({fillOpacity: shape ? 0.7 : 0.75}));
        add(`lotes:${category}`, layer);
      } else if (shape) {
        const colour = (o.layer_colours[kind] || {})[category] || '#cbd5e1';
        const reference = kind === 'referencia';
        add(kind, L.polygon(shape, {color: colour, weight: reference ? 2.5 : 1, dashArray: reference ? null : '4 3',
          fillColor: colour, fillOpacity: reference ? 0.06 : 0.45}).bindPopup(popup));
      }
    });
    const swatch = (colour, name) => `<i class="swatch" style="background:${colour}"></i>${esc(name)}`;
    const overlays = {};
    Object.entries(o.colours).filter(([c]) => groups[`lotes:${c}`]).forEach(([c, colour]) => {
      groups[`lotes:${c}`].addTo(map);
      overlays[swatch(colour, c)] = groups[`lotes:${c}`];
    });
    ['areas', 'referencia'].filter((k) => groups[k]).forEach((k) => {
      groups[k].addTo(map);
      if (k === 'referencia') groups[k].eachLayer((layer) => layer.bringToBack());
      const colours = Object.values(o.layer_colours[k] || {});
      overlays[`<span class="swatches">${colours.slice(0, 3).map((c) => `<i class="swatch" style="background:${c}"></i>`).join('')}</span>${esc(LAYER_NAMES[k] || k)}`] = groups[k];
    });
    L.control.layers({'Satélite': satellite, Mapa: streets}, overlays, {collapsed: false}).addTo(map);
    const bounds = lots.flatMap((r) => (r[4] ? JSON.parse(r[4]) : [[r[1], r[0]]]));
    // Keep the lots clear of the layer control on the right.
    map.fitBounds(bounds, {paddingTopLeft: [24, 24], paddingBottomRight: [240, 24]});
  }).catch(() => {
    box.innerHTML = '<div class="empty">O mapa precisa de conexão com a internet para carregar.</div>';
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
  } else if (target.hasAttribute('data-clear')) {
    state.filters = {};
    document.querySelectorAll('[data-filter]').forEach((s) => { s.value = ''; });
    updateClear(); writeUrl(); load();
  } else if (target.hasAttribute('data-theme-toggle')) {
    applyTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
  }
});

document.addEventListener('change', (event) => {
  const select = event.target.closest('select[data-filter]');
  if (!select) return;
  if (select.value) state.filters[select.dataset.filter] = select.value;
  else delete state.filters[select.dataset.filter];
  updateClear(); writeUrl(); load();
});

let resizeTimer;
addEventListener('resize', () => {
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(() => {
    if (!state.data) return;
    const page = state.report.pages[state.page];
    page.visuals.filter((v) => v.kind === 'timeseries')
      .forEach((v) => draw(v, $(`[data-visual="${CSS.escape(v.id)}"]`), state.data.visuals[v.id] || [], (state.data.extras || {})[v.id] || []));
    state.maps.forEach((m) => m.invalidateSize());
  }, 150);
});

(async function start() {
  state.report = await (await fetch('/api/report')).json();
  readUrl();
  loadFont(state.report.theme.font);
  renderFrame();
  applyTheme(initialTheme());
  await load();
}());
