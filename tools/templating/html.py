"""DAX measures that return HTML, CSS and SVG for the "HTML Content" visual.

Every component returns the text of one DAX measure. Each measure carries the shared stylesheet, so any
measure can be dropped on any page. Rules that keep the output valid:
- HTML attributes use single quotes, so DAX strings never need escaped double quotes;
- SVG coordinates use FORMAT(..., "en-US") so the decimal separator is always a dot;
- displayed numbers use the model culture (pt-BR) through the format strings given by each project.
"""
from __future__ import annotations

PALETTE = ["#2563eb", "#16a34a", "#f59e0b", "#db2777", "#7c3aed", "#0891b2", "#dc2626", "#65a30d"]

CSS = (
    "<style>"
    ".w,.kp,.hd{font-family:Segoe UI,Arial,sans-serif;color:#1f2937;box-sizing:border-box}"
    ".w{background:#fff;border:1px solid #e5e9f0;border-radius:14px;padding:14px 16px;height:100%;overflow:hidden;display:flex;flex-direction:column}"
    ".w h3{margin:0 0 10px;font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#64748b}"
    ".e{margin:auto;color:#94a3b8;font-size:12px}"
    ".hd{display:flex;align-items:center;justify-content:space-between;gap:16px;height:100%;padding:0 20px;border-radius:14px;"
    "background:linear-gradient(120deg,#0f2a44,#1d4f7a);color:#fff}"
    ".hd h1{margin:0;font-size:20px;font-weight:700}.hd p{margin:2px 0 0;font-size:12px;opacity:.75}"
    ".hd span{font-size:11px;padding:5px 10px;border-radius:999px;background:rgba(255,255,255,.14);white-space:nowrap}"
    ".kp{display:flex;gap:12px;height:100%}"
    ".kp>div{flex:1;min-width:0;display:flex;flex-direction:column;justify-content:center;padding:10px 16px;background:#fff;"
    "border:1px solid #e5e9f0;border-top:3px solid var(--c);border-radius:14px}"
    ".kp span{font-size:11px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:#64748b}"
    ".kp b{margin-top:4px;font-size:24px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
    ".kp small{margin-top:2px;font-size:11px;color:#94a3b8;white-space:nowrap}"
    ".bs{display:flex;flex-direction:column;gap:7px;overflow:auto}"
    ".br{display:grid;grid-template-columns:minmax(70px,34%) 1fr auto;align-items:center;gap:10px;font-size:12px}"
    ".br span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#475569}"
    ".br b{font-weight:600;min-width:64px;text-align:right}"
    ".tr{height:10px;border-radius:6px;background:#eef2f7;overflow:hidden}"
    ".tr i{display:block;height:100%;border-radius:6px;background:var(--c,#2563eb)}"
    ".lg{display:flex;flex-wrap:wrap;gap:4px 14px;margin:-4px 0 6px;font-size:11px;color:#64748b}"
    ".lg i{display:inline-block;width:10px;height:10px;margin-right:5px;border-radius:3px;vertical-align:-1px}"
    "svg text{font-family:Segoe UI,Arial,sans-serif}"
    ".dn{display:flex;align-items:center;gap:14px;flex:1;min-height:0}.dn svg{height:100%;max-height:190px;flex:0 0 auto}"
    ".dn ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px;font-size:12px;min-width:0;flex:1}"
    ".dn li{display:flex;align-items:center;gap:8px;color:#475569}.dn li i{width:10px;height:10px;border-radius:3px;flex:0 0 auto}"
    ".dn li span{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.dn li b{color:#1f2937}"
    ".tb{overflow:auto;flex:1}.tb table{width:100%;border-collapse:collapse;font-size:12px}"
    ".tb th{position:sticky;top:0;background:#f8fafc;color:#64748b;font-size:10.5px;text-transform:uppercase;letter-spacing:.04em;"
    "text-align:left;padding:7px 8px;border-bottom:1px solid #e5e9f0}"
    ".tb td{padding:6px 8px;border-bottom:1px solid #f1f4f8;white-space:nowrap}.tb .n{text-align:right;font-variant-numeric:tabular-nums}"
    ".pg{display:flex;flex-direction:column;justify-content:space-evenly;flex:1;gap:10px}"
    ".pr{display:grid;grid-template-columns:1fr auto;gap:4px 10px;font-size:12px;color:#475569}"
    ".pr b{color:#1f2937}.pr .tr{grid-column:1/3;height:12px}.pr small{grid-column:1/3;color:#94a3b8;font-size:11px}"
    "</style>"
)


def s(text: str) -> str:
    """A DAX string literal."""
    return '"' + text.replace('"', '""') + '"'


def coord(expression: str) -> str:
    return f'FORMAT({expression}, "0.0", "en-US")'


def color(index_expression: str) -> str:
    """Palette colour for a 0-based index."""
    return f'MID({s(",".join(PALETTE))}, MOD({index_expression}, {len(PALETTE)}) * 8 + 1, 7)'


def card(title: str, body: str) -> str:
    return f'{s(CSS + "<div class=" + chr(39) + "w" + chr(39) + "><h3>" + title + "</h3>")} & {body} & "</div>"'


def header(title: str, subtitle: str, date_expression: str) -> str:
    return f"""VAR _d = {date_expression}
RETURN
    {s(CSS + "<div class='hd'><div><h1>" + title + "</h1><p>" + subtitle + "</p></div><span>")}
        & IF(ISBLANK(_d), "Sem dados", "Dados até " & FORMAT(_d, "dd/MM/yyyy")) & "</span></div>\""""


def kpis(items: list[tuple]) -> str:
    """items: (label, DAX value, format, DAX note text or None)."""
    lines = [f"VAR _k{i} = {value}" for i, (_, value, _, _) in enumerate(items)]
    parts = []
    for i, (label, _, fmt, note) in enumerate(items):
        parts.append(
            f"\"<div style='--c:{PALETTE[i % len(PALETTE)]}'><span>{label}</span><b>\" & "
            f"IF(ISBLANK(_k{i}), \"–\", FORMAT(_k{i}, {s(fmt)})) & \"</b><small>\" & {note or s('')} & \"</small></div>\"")
    return "\n".join(lines) + "\nRETURN\n    " + s(CSS + "<div class='kp'>") + " & " + "\n        & ".join(parts) + ' & "</div>"'


def bars(title: str, column: str, value: str, fmt: str, top: int | None = None, tone: str = "#2563eb") -> str:
    """Horizontal bars, one per value of `column`, largest first."""
    rows = f"TOPN({top}, _t, [@v], DESC)" if top else "_t"
    return f"""VAR _t = FILTER(ADDCOLUMNS(VALUES({column}), "@v", {value}), NOT ISBLANK([@v]) && [@v] <> 0)
VAR _r = {rows}
VAR _max = MAXX(_r, ABS([@v]))
VAR _body =
    CONCATENATEX(
        _r,
        "<div class='br'><span title='" & {column} & "'>" & {column} & "</span><div class='tr'><i style='--c:{tone};width:"
            & {coord("DIVIDE(ABS([@v]), _max) * 100")} & "%'></i></div><b>" & FORMAT([@v], {s(fmt)}) & "</b></div>",
        "",
        [@v], DESC
    )
RETURN
    {card(title, 'IF(ISBLANK(_max), "<p class=' + chr(39) + 'e' + chr(39) + '>Sem dados para os filtros</p>", "<div class=' + chr(39) + 'bs' + chr(39) + '>" & _body & "</div>")')}"""


def timeseries(title: str, key: str, label: str, series: list[tuple], fmt: str) -> str:
    """Columns and/or lines over an ordered axis. series: (name, DAX value, colour, "bar" | "line")."""
    base = key.split("[")[0]
    cols = ", ".join(f'"@s{i}", {value}' for i, (_, value, _, _) in enumerate(series))
    present = " || ".join(f"NOT ISBLANK([@s{i}])" for i in range(len(series)))
    maxes = "\n".join(f"VAR _m{i} = MAXX(_t, [@s{i}])" for i in range(len(series)))
    biggest = "0"
    for i in range(len(series)):
        biggest = f"MAX({biggest}, COALESCE(_m{i}, 0))"
    bar_series = [i for i, item in enumerate(series) if item[3] == "bar"]
    parts = []
    for slot, i in enumerate(bar_series):
        name, _, tone, _ = series[i]
        x = f"40 + ([@i] - 1) * _bw + _bw * 0.15 + {slot} * _bw * 0.7 / {len(bar_series)}"
        h = f"DIVIDE([@s{i}], _max) * 165"
        parts.append(f"""CONCATENATEX(FILTER(_x, NOT ISBLANK([@s{i}])),
            "<rect x='" & {coord(x)} & "' y='" & {coord(f"190 - {h}")} & "' width='" & {coord(f"_bw * 0.7 / {len(bar_series)}")}
                & "' height='" & {coord(h)} & "' rx='2' fill='{tone}'><title>" & {label} & ": " & FORMAT([@s{i}], {s(fmt)}) & "</title></rect>",
            "", {key}, ASC)""")
    for i, (name, _, tone, kind) in enumerate(series):
        if kind != "line":
            continue
        x, y = "40 + ([@i] - 0.5) * _bw", f"190 - DIVIDE([@s{i}], _max) * 165"
        parts.append(f""""<polyline fill='none' stroke='{tone}' stroke-width='2.5' stroke-linejoin='round' points='"
            & CONCATENATEX(FILTER(_x, NOT ISBLANK([@s{i}])), {coord(x)} & "," & {coord(y)}, " ", {key}, ASC) & "'/>"
            & CONCATENATEX(FILTER(_x, NOT ISBLANK([@s{i}])),
                "<circle cx='" & {coord(x)} & "' cy='" & {coord(y)} & "' r='3' fill='#fff' stroke='{tone}' stroke-width='2'><title>"
                    & {label} & ": " & FORMAT([@s{i}], {s(fmt)}) & "</title></circle>", "", {key}, ASC)""")
    legend = "".join(f"<span><i style='background:{tone}'></i>{name}</span>" for name, _, tone, _ in series)
    labels = f"""CONCATENATEX(FILTER(_x, MOD([@i] - 1, _step) = 0),
            "<text x='" & {coord("40 + ([@i] - 0.5) * _bw")} & "' y='212' font-size='10' fill='#94a3b8' text-anchor='middle'>" & {label} & "</text>",
            "", {key}, ASC)"""
    grid = "".join(f"<line x1='40' x2='600' y1='{y}' y2='{y}' stroke='#eef2f7'/>" for y in (25, 80, 135, 190))
    svg_open = "<svg viewBox='0 0 600 220' style='width:100%;flex:1;min-height:0'>" + grid
    return f"""VAR _t = FILTER(ADDCOLUMNS(SUMMARIZE({base}, {key}, {label}), {cols}), {present})
VAR _x = ADDCOLUMNS(_t, "@i", RANKX(_t, {key}, , ASC, Dense))
VAR _n = COUNTROWS(_t)
{maxes}
VAR _max = {biggest}
VAR _bw = DIVIDE(560, _n)
VAR _step = MAX(1, CEILING(DIVIDE(_n, 12), 1))
VAR _svg =
    {s(svg_open)}
        & "<text x='36' y='29' font-size='10' fill='#94a3b8' text-anchor='end'>" & FORMAT(_max, {s(fmt)}) & "</text>"
        & {(chr(10) + "        & ").join(parts)}
        & {labels}
        & "</svg>"
RETURN
    {card(title, s("<div class='lg'>" + legend + "</div>") + ' & IF(_n = 0 || _max = 0, "<p class=' + chr(39) + 'e' + chr(39) + '>Sem dados para os filtros</p>", _svg)')}"""


def donut(title: str, column: str, value: str, fmt: str, center_label: str = "Total") -> str:
    """Share of `value` by `column`; slices ordered from largest."""
    order = f"[@v] > _v || ([@v] = _v && {column} < _c)"
    return f"""VAR _t = FILTER(ADDCOLUMNS(VALUES({column}), "@v", {value}), [@v] > 0)
VAR _tot = SUMX(_t, [@v])
VAR _p = ADDCOLUMNS(_t, "@p", DIVIDE([@v], _tot) * 100)
VAR _s =
    ADDCOLUMNS(
        _p,
        "@o", VAR _v = [@v] VAR _c = {column} RETURN SUMX(FILTER(_p, {order}), [@p]),
        "@i", VAR _v = [@v] VAR _c = {column} RETURN COUNTROWS(FILTER(_p, {order})) + 0
    )
VAR _rings =
    CONCATENATEX(
        _s,
        "<circle cx='21' cy='21' r='15.915' fill='none' stroke-width='6' stroke='" & {color("[@i]")}
            & "' stroke-dasharray='" & {coord("[@p]")} & " " & {coord("100 - [@p]")}
            & "' stroke-dashoffset='" & {coord("25 - [@o]")} & "'><title>" & {column} & ": " & FORMAT([@v], {s(fmt)}) & "</title></circle>",
        "", [@i], ASC
    )
VAR _legend =
    CONCATENATEX(
        TOPN(7, _s, [@v], DESC),
        "<li><i style='background:" & {color("[@i]")} & "'></i><span>" & {column} & "</span><b>" & FORMAT(DIVIDE([@p], 100), "0%") & "</b></li>",
        "", [@i], ASC
    )
VAR _chart =
    "<div class='dn'><svg viewBox='0 0 42 42'><circle cx='21' cy='21' r='15.915' fill='none' stroke='#eef2f7' stroke-width='6'/>"
        & _rings
        & "<text x='21' y='20.5' font-size='4.2' font-weight='700' text-anchor='middle' fill='#1f2937'>" & FORMAT(_tot, {s(fmt)}) & "</text>"
        & "<text x='21' y='25' font-size='2.6' text-anchor='middle' fill='#94a3b8'>{center_label}</text></svg><ul>" & _legend & "</ul></div>"
RETURN
    {card(title, 'IF(ISBLANK(_tot), "<p class=' + chr(39) + 'e' + chr(39) + '>Sem dados para os filtros</p>", _chart)')}"""


def table(title: str, groups: list[tuple[str, str]], values: list[tuple], top: int | None = None) -> str:
    """groups: (DAX column, header); values: (header, DAX value, format). Sorted by the first value, with a data bar."""
    base = groups[0][0].split("[")[0]
    cols = ", ".join(f'"@{i}", {value}' for i, (_, value, _) in enumerate(values))
    rows = f"TOPN({top}, _f, [@0], DESC)" if top else "_f"
    head = "".join(f"<th>{h}</th>" for _, h in groups) + "".join(f"<th class='n'>{h}</th>" for h, _, _ in values)
    cells = ' & '.join(f'"<td>" & {col} & "</td>"' for col, _ in groups)
    first = (f"\"<td class='n' style='background:linear-gradient(90deg,#dbeafe \" & {coord('DIVIDE([@0], _mx) * 100')} "
             f"& \"%,transparent 0)'>\" & FORMAT([@0], {s(values[0][2])}) & \"</td>\"")
    rest = " & ".join(f"\"<td class='n'>\" & FORMAT([@{i}], {s(fmt)}) & \"</td>\"" for i, (_, _, fmt) in enumerate(values) if i)
    row_body = " & ".join(part for part in (cells, first, rest) if part)
    return f"""VAR _t = ADDCOLUMNS(SUMMARIZE({base}, {", ".join(col for col, _ in groups)}), {cols})
VAR _f = FILTER(_t, NOT ISBLANK([@0]))
VAR _r = {rows}
VAR _mx = MAXX(_r, [@0])
VAR _body = CONCATENATEX(_r, "<tr>" & {row_body} & "</tr>", "", [@0], DESC)
RETURN
    {card(title, s("<div class='tb'><table><thead><tr>" + head + "</tr></thead><tbody>") + ' & _body & "</tbody></table></div>"')}"""


def progress(title: str, items: list[tuple]) -> str:
    """items: (label, DAX value, DAX target, format). Bars show value / target."""
    lines, parts = [], []
    for i, (label, value, target, fmt) in enumerate(items):
        lines += [f"VAR _v{i} = {value}", f"VAR _g{i} = {target}"]
        tone = PALETTE[i % len(PALETTE)]
        parts.append(
            f"\"<div class='pr'><span>{label}</span><b>\" & FORMAT(DIVIDE(_v{i}, _g{i}), \"0.0%\") & \"</b>"
            f"<div class='tr'><i style='--c:{tone};width:\" & {coord(f'MIN(DIVIDE(_v{i}, _g{i}), 1) * 100')} & \"%'></i></div>"
            f"<small>\" & FORMAT(_v{i}, {s(fmt)}) & \" de \" & FORMAT(_g{i}, {s(fmt)}) & \"</small></div>\"")
    body = '"<div class=' + "'pg'" + '>" & ' + " & ".join(parts) + ' & "</div>"'
    return "\n".join(lines) + "\nRETURN\n    " + card(title, body)


def scatter_map(title: str, table_name: str, x: str, y: str, category: str, label: str, colours: dict[str, str]) -> str:
    """Points placed by x/y (e.g. longitude/latitude). Every row is drawn in grey; filtered rows in their colour."""
    t = f"'{table_name}'"
    fill = "SWITCH([@c], " + ", ".join(f"{s(k)}, {s(v)}" for k, v in colours.items()) + ', "#64748b")'
    legend = "".join(f"<span><i style='background:{v}'></i>{k}</span>" for k, v in colours.items())
    point = lambda r, fill_expr, extra: (  # noqa: E731
        f"\"<circle cx='\" & {coord('20 + ([@x] - _x0) * _k')} & \"' cy='\" & {coord('300 - ([@y] - _y0) * _k')} "
        f"& \"' r='{r}' fill='\" & {fill_expr} & \"'{extra}\"")
    return f"""VAR _all = SELECTCOLUMNS(ALL({t}), "@x", {t}[{x}], "@y", {t}[{y}])
VAR _x0 = MINX(_all, [@x])
VAR _y0 = MINX(_all, [@y])
VAR _k = MIN(DIVIDE(560, MAXX(_all, [@x]) - _x0), DIVIDE(280, MAXX(_all, [@y]) - _y0))
VAR _sel = SELECTCOLUMNS({t}, "@x", {t}[{x}], "@y", {t}[{y}], "@c", {t}[{category}], "@l", {t}[{label}])
VAR _base = CONCATENATEX(_all, {point(3.2, s("#e2e8f0"), "/>")}, "")
VAR _dots = CONCATENATEX(_sel, {point(4, fill, "><title>")} & [@l] & " · " & [@c] & "</title></circle>", "")
RETURN
    {card(title, s("<div class='lg'>" + legend + "</div><svg viewBox='0 0 600 320' style='width:100%;flex:1;min-height:0'>") + ' & _base & _dots & "</svg>"')}"""
