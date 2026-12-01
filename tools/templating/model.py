"""Project specification and writers: SQLite database, Power BI semantic model (TMDL) and report (PBIR-legacy).

A project is described once (tables + rows, relationships, measures, pages) and written as a Power BI
Project (.pbip) that Power BI Desktop opens directly, plus the SQLite file its queries read.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

HTML_VISUAL = "htmlContent443BE3AD55E043BF878BED274D3A6855"  # "HTML Content" (AppSource)
ODBC_DRIVER = "SQLite3 ODBC Driver"
DEFAULT_ROOT = r"C:\pbi-templates"  # replaced by scripts/set-local-path.ps1 with the clone location
PAGE_W, PAGE_H = 1280, 720

# kind: (SQLite type, TMDL dataType, Power Query type, default format, default summarizeBy)
TYPES = {
    "int": ("INTEGER", "int64", "Int64.Type", "#,0", "sum"),
    "num": ("REAL", "double", "type number", "#,0.00", "sum"),
    "money": ("REAL", "double", "type number", "R$ #,0.00", "sum"),
    "text": ("TEXT", "string", "type text", None, "none"),
    "date": ("DATE", "dateTime", "type date", "dd/MM/yyyy", "none"),
}


def guid(*parts: object) -> str:
    """Stable GUIDs keep regenerated files identical when nothing changed."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "pbi-templates/" + "/".join(map(str, parts))))


@dataclass
class Col:
    name: str
    kind: str = "text"
    key: bool = False  # identifiers are never summed
    fmt: str | None = None
    sort_by: str | None = None
    hidden: bool = False


@dataclass
class Table:
    name: str
    columns: list[Col]
    rows: list[tuple]
    calendar: bool = False  # marks the table as the model's date table (column "data")


@dataclass
class Measure:
    name: str
    expression: str
    fmt: str | None = None
    folder: str | None = None


@dataclass
class Html:
    measure: str
    height: int | None = None  # rows of the chart grid use the remaining height when None
    span: int = 1  # 1 = half width, 2 = full width (charts grid)


@dataclass
class Slicer:
    table: str
    column: str
    label: str


@dataclass
class Page:
    name: str
    header: str  # HTML measure for the title bar
    kpis: str | None  # HTML measure for the KPI strip
    charts: list[Html]
    slicers: list[Slicer] = field(default_factory=list)


@dataclass
class Project:
    core: str
    slug: str
    title: str
    description: str
    tables: list[Table]
    relationships: list[tuple[str, str]]  # ("many_table.column", "one_table.column")
    measures: list[Measure]
    pages: list[Page]
    notes: list[str] = field(default_factory=list)

    @property
    def folder(self) -> str:
        return f"{self.core}/{self.slug}"


# ---------------------------------------------------------------- SQLite

def write_sqlite(project: Project, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    with sqlite3.connect(path) as db:
        for table in project.tables:
            columns = ", ".join(f'"{c.name}" {TYPES[c.kind][0]}' for c in table.columns)
            db.execute(f'CREATE TABLE "{table.name}" ({columns})')
            marks = ", ".join("?" for _ in table.columns)
            db.executemany(f'INSERT INTO "{table.name}" VALUES ({marks})',
                           [tuple(v.isoformat() if isinstance(v, date) else v for v in row) for row in table.rows])
        db.commit()
        db.execute("VACUUM")


# ---------------------------------------------------------------- semantic model (TMDL)

def _q(name: str) -> str:
    return name if name.replace("_", "").isalnum() and name.isascii() and not name[0].isdigit() else f"'{name}'"


def _block(text: str, indent: int) -> list[str]:
    pad = "\t" * indent
    return [pad + line if line.strip() else "" for line in text.strip("\n").splitlines()]


def _table_tmdl(project: Project, table: Table) -> str:
    lines = [f"table {_q(table.name)}", f"\tlineageTag: {guid(project.slug, table.name)}"]
    if table.calendar:
        lines.append("\tdataCategory: Time")
    lines.append("")
    for col in table.columns:
        _, dtype, _, fmt, summarize = TYPES[col.kind]
        lines.append(f"\tcolumn {_q(col.name)}")
        lines.append(f"\t\tdataType: {dtype}")
        if table.calendar and col.name == "data":
            lines.append("\t\tisKey")
        if col.hidden:
            lines.append("\t\tisHidden")
        if col.fmt or fmt:
            lines.append(f"\t\tformatString: {col.fmt or fmt}")
        lines.append(f"\t\tlineageTag: {guid(project.slug, table.name, col.name)}")
        lines.append(f"\t\tsummarizeBy: {'none' if col.key else summarize}")
        lines.append(f"\t\tsourceColumn: {col.name}")
        if col.sort_by:
            lines.append(f"\t\tsortByColumn: {_q(col.sort_by)}")
        lines += ["", "\t\tannotation SummarizationSetBy = Automatic", ""]
    types = ", ".join(f'{{"{c.name}", {TYPES[c.kind][2]}}}' for c in table.columns)
    lines += [f"\tpartition {_q(table.name)} = m", "\t\tmode: import", "\t\tsource ="]
    lines += _block(f"""
let
    Source = SQLiteTable("{table.name}"),
    Typed = Table.TransformColumnTypes(Source, {{{types}}})
in
    Typed
""", 4)
    return "\n".join(lines) + "\n"


def _measures_tmdl(project: Project) -> str:
    lines = ["table Medidas", f"\tlineageTag: {guid(project.slug, 'Medidas')}", ""]
    for m in project.measures:
        lines.append(f"\tmeasure {_q(m.name)} = ```")
        lines += _block(m.expression, 3)
        lines.append("\t\t\t```")
        if m.fmt:
            lines.append(f"\t\tformatString: {m.fmt}")
        if m.folder:
            lines.append(f"\t\tdisplayFolder: {m.folder}")
        lines += [f"\t\tlineageTag: {guid(project.slug, 'measure', m.name)}", ""]
    lines += ["\tcolumn Medidas", "\t\tdataType: string", "\t\tisHidden",
              f"\t\tlineageTag: {guid(project.slug, 'Medidas', 'column')}", "\t\tsummarizeBy: none",
              "\t\tsourceColumn: Medidas", "", "\t\tannotation SummarizationSetBy = Automatic", "",
              "\tpartition Medidas = m", "\t\tmode: import", "\t\tsource ="]
    lines += _block('let\n    Source = #table(type table [Medidas = text], {})\nin\n    Source', 4)
    return "\n".join(lines) + "\n"


def connection_m(project: Project) -> tuple[str, str, str]:
    """The three Power Query items every project shares: folder parameter and two connection functions."""
    folder = DEFAULT_ROOT + "\\" + project.folder.replace("/", "\\")
    parameter = f'"{folder}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
    connection = f'"Driver={{{ODBC_DRIVER}}};Database=" & ProjectFolder & "\\data\\{project.slug}.sqlite;"'
    table_fn = f"""(tableName as text) as table =>
let
    // Every table of the project database, through the SQLite ODBC driver
    Source = Odbc.DataSource({connection}, [HierarchicalNavigation = false]),
    Data = Table.SelectRows(Source, each [Name] = tableName){{0}}[Data]
in
    Data"""
    query_fn = f"""(sql as text) as table =>
let
    // Any SQL against the project database, e.g. SQLiteQuery("SELECT * FROM {project.tables[0].name} LIMIT 10")
    Source = Odbc.Query({connection}, sql)
in
    Source"""
    return parameter, table_fn, query_fn


def _expressions_tmdl(project: Project) -> str:
    parameter, table_fn, query_fn = connection_m(project)
    lines = [f"expression ProjectFolder = {parameter}", f"\tlineageTag: {guid(project.slug, 'ProjectFolder')}",
             "", "\tannotation PBI_ResultType = Text", ""]
    for name, body in (("SQLiteTable", table_fn), ("SQLiteQuery", query_fn)):
        lines.append(f"expression {name} = ```")
        lines += _block(body, 2)
        lines.append("\t\t```")
        lines += [f"\tlineageTag: {guid(project.slug, name)}", "", "\tannotation PBI_ResultType = Function", ""]
    return "\n".join(lines)


def write_semantic_model(project: Project, root: Path) -> None:
    model = root / f"{project.slug}.SemanticModel"
    definition = model / "definition"
    (definition / "tables").mkdir(parents=True, exist_ok=True)
    (model / "definition.pbism").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.0", "settings": {}}, indent=2) + "\n", encoding="utf-8")
    (definition / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1567\n", encoding="utf-8")
    tables = [t.name for t in project.tables] + ["Medidas"]
    (definition / "model.tmdl").write_text("\n".join([
        "model Model", "\tculture: pt-BR", "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: pt-BR", "\tdataAccessOptions", "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
        *[f"ref table {_q(t)}" for t in tables], ""]), encoding="utf-8")
    (definition / "expressions.tmdl").write_text(_expressions_tmdl(project), encoding="utf-8")
    for table in project.tables:
        (definition / "tables" / f"{table.name}.tmdl").write_text(_table_tmdl(project, table), encoding="utf-8")
    (definition / "tables" / "Medidas.tmdl").write_text(_measures_tmdl(project), encoding="utf-8")
    relationships = []
    for source, target in project.relationships:
        (ft, fc), (tt, tc) = source.split("."), target.split(".")
        relationships += [f"relationship {guid(project.slug, source, target)}",
                          f"\tfromColumn: {_q(ft)}.{_q(fc)}", f"\ttoColumn: {_q(tt)}.{_q(tc)}", ""]
    (definition / "relationships.tmdl").write_text("\n".join(relationships), encoding="utf-8")


# ---------------------------------------------------------------- report (PBIR-legacy report.json)

def _literal(value: str) -> dict:
    return {"expr": {"Literal": {"Value": value}}}


def _container(name: str, x: int, y: int, w: int, h: int, z: int, visual: dict) -> dict:
    config = {"name": name, "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}}],
              "singleVisual": visual}
    return {"x": x, "y": y, "z": z, "width": w, "height": h, "config": json.dumps(config, ensure_ascii=False), "filters": "[]"}


def _html_visual(measure: str) -> dict:
    return {
        "visualType": HTML_VISUAL,
        "projections": {"content": [{"queryRef": f"Medidas.{measure}"}]},
        "prototypeQuery": {"Version": 2, "From": [{"Name": "m", "Entity": "Medidas", "Type": 0}],
                           "Select": [{"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure},
                                       "Name": f"Medidas.{measure}", "NativeReferenceName": measure}]},
        "drillFilterOtherVisuals": True,
        "vcObjects": {"background": [{"properties": {"show": _literal("false")}}],
                      "title": [{"properties": {"show": _literal("false")}}],
                      "padding": [{"properties": {k: _literal("0D") for k in ("top", "bottom", "left", "right")}}]},
    }


def _slicer_visual(slicer: Slicer) -> dict:
    ref = f"{slicer.table}.{slicer.column}"
    return {
        "visualType": "slicer",
        "projections": {"Values": [{"queryRef": ref, "active": True}]},
        "prototypeQuery": {"Version": 2, "From": [{"Name": "t", "Entity": slicer.table, "Type": 0}],
                           "Select": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": slicer.column},
                                       "Name": ref, "NativeReferenceName": slicer.label}]},
        "drillFilterOtherVisuals": True,
        "objects": {"data": [{"properties": {"mode": _literal("'Dropdown'")}}],
                    "header": [{"properties": {"show": _literal("true"), "text": _literal(f"'{slicer.label}'"),
                                               "fontColor": {"solid": {"color": _literal("'#64748B'")}}}}]},
        "vcObjects": {"background": [{"properties": {"color": {"solid": {"color": _literal("'#FFFFFF'")}},
                                                     "transparency": _literal("0D")}}],
                      "border": [{"properties": {"show": _literal("true"), "color": {"solid": {"color": _literal("'#E5E9F0'")}},
                                                 "radius": _literal("12D")}}]},
    }


def _page_layout(project: Project, page: Page, index: int) -> dict:
    margin, gap = 16, 12
    width = PAGE_W - 2 * margin
    visuals, z = [], 0

    def add(visual: dict, x: int, y: int, w: int, h: int) -> None:
        nonlocal z
        visuals.append(_container(guid(project.slug, page.name, z)[:20].replace("-", ""), x, y, w, h, z * 1000, visual))
        z += 1

    # Header on the left, slicers on the right of the same band.
    slicer_w, header_h = 190, 64
    slicers_w = len(page.slicers) * (slicer_w + gap)
    add(_html_visual(page.header), margin, margin, width - slicers_w, header_h)
    for i, slicer in enumerate(page.slicers):
        add(_slicer_visual(slicer), PAGE_W - margin - (len(page.slicers) - i) * (slicer_w + gap) + gap, margin, slicer_w, header_h)
    y = margin + header_h + gap
    if page.kpis:
        add(_html_visual(page.kpis), margin, y, width, 96)
        y += 96 + gap
    # Charts: two columns; a span-2 chart takes a whole row. Rows share the remaining height.
    rows, row = [], []
    for chart in page.charts:
        if chart.span == 2 or len(row) == 2:
            if row:
                rows.append(row)
            row = []
        row.append(chart)
        if chart.span == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    fixed = sum(max(c.height or 0 for c in r) for r in rows)
    flexible = [r for r in rows if not any(c.height for c in r)]
    free = PAGE_H - margin - y - gap * (len(rows) - 1) - fixed
    for r in rows:
        h = max(c.height or 0 for c in r) or free // max(1, len(flexible))
        cell = (width - gap) // 2
        x = margin
        for chart in r:
            w = width if chart.span == 2 or len(r) == 1 else cell
            add(_html_visual(chart.measure), x, y, w, h)
            x += w + gap
        y += h + gap
    background = {"background": [{"properties": {"color": {"solid": {"color": _literal("'#F4F6FA'")}},
                                                 "transparency": _literal("0D")}}]}
    return {"name": guid(project.slug, "page", page.name)[:20].replace("-", ""), "displayName": page.name,
            "filters": "[]", "ordinal": index, "visualContainers": visuals,
            "config": json.dumps({"objects": background}), "displayOption": 1, "width": PAGE_W, "height": PAGE_H}


def write_report(project: Project, root: Path) -> None:
    report = root / f"{project.slug}.Report"
    report.mkdir(parents=True, exist_ok=True)
    (report / "definition.pbir").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/1.0.0/schema.json",
        "version": "4.0", "datasetReference": {"byPath": {"path": f"../{project.slug}.SemanticModel"}}}, indent=2) + "\n",
        encoding="utf-8")
    config = {"version": "5.59", "activeSectionIndex": 0, "defaultDrillFilterOtherVisuals": True,
              "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": 1, "useNewFilterPaneExperience": True,
                           "allowChangeFilterTypes": True, "useEnhancedTooltips": True}}
    layout = {"config": json.dumps(config), "layoutOptimization": 0, "publicCustomVisuals": [HTML_VISUAL],
              "sections": [_page_layout(project, page, i) for i, page in enumerate(project.pages)]}
    (report / "report.json").write_text(json.dumps(layout, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_pbip(project: Project, root: Path) -> None:
    (root / f"{project.slug}.pbip").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0", "artifacts": [{"report": {"path": f"{project.slug}.Report"}}],
        "settings": {"enableAutoRecovery": True}}, indent=2) + "\n", encoding="utf-8")


def write_connection_script(project: Project, root: Path) -> None:
    parameter, table_fn, query_fn = connection_m(project)
    first = project.tables[0].name
    text = f"""// Power Query (M) connection for {project.title}.
// The semantic model already contains these three queries; this file is the reference copy.
// Requirement: the free SQLite ODBC driver ("{ODBC_DRIVER}"), see the repository README.

// 1. ProjectFolder (parameter) - the folder of this project on your machine.
//    Change it in Power BI: Transform data > Edit parameters, or run scripts/set-local-path.ps1 once.
ProjectFolder = {parameter};

// 2. SQLiteTable - loads one table of data/{project.slug}.sqlite. Every table of the model uses it:
//    Source = SQLiteTable("{first}")
SQLiteTable = {table_fn};

// 3. SQLiteQuery - runs any SQL against the same database (Power BI asks once to approve native queries).
SQLiteQuery = {query_fn};
"""
    (root / "connection.pq").write_text(text, encoding="utf-8")
