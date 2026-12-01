"""Builds every template: SQLite database, Power BI Project (.pbip), connection script and README.

Usage (from the repository root):  python tools/build.py [core/slug ...]
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from projects import agro, dp, residencial, vendas  # noqa: E402
from templating.model import (ODBC_DRIVER, Project, write_connection_script, write_pbip, write_report,  # noqa: E402
                              write_semantic_model, write_sqlite)

ROOT = Path(__file__).resolve().parent.parent
BUILDERS = [agro.resultado_desmama, agro.cotacoes_arroba, agro.inventario_bovino, agro.resultado_estacao,
            dp.headcount, dp.folha_de_obra, residencial.loteamento, vendas.balanco_anual, vendas.analise_varejo]


def project_readme(project: Project) -> str:
    tables = "\n".join(f"| `{t.name}` | {len(t.rows):,} | {', '.join(f'`{c.name}`' for c in t.columns)} |" for t in project.tables)
    measures = ", ".join(f"`{m.name}`" for m in project.measures if m.folder != "HTML")
    pages = "\n".join(f"- **{p.name}**: {', '.join(f'`{c.measure}`' for c in p.charts)}" +
                      (f" · slicers: {', '.join(s.label for s in p.slicers)}" if p.slicers else "") for p in project.pages)
    relationships = "\n".join(f"- `{a}` → `{b}`" for a, b in project.relationships) or "- none"
    notes = "".join(f"\n> {note}\n" for note in project.notes)
    return f"""# {project.title}

{project.description}

| File | What it is |
| --- | --- |
| `{project.slug}.pbip` | Power BI Project: open it in Power BI Desktop |
| `{project.slug}.SemanticModel/` | Model in TMDL: tables, relationships, measures and Power Query |
| `{project.slug}.Report/` | Report pages; every visual is an HTML measure rendered by the *HTML Content* visual |
| `data/{project.slug}.sqlite` | Local database with synthetic data |
| `connection.pq` | The Power Query (M) connection used by every table |

## Data

| Table | Rows | Columns |
| --- | ---: | --- |
{tables}

Relationships:

{relationships}

## Report

{pages}

Business measures: {measures}.

HTML measures live in the `HTML` display folder of the `Medidas` table and can be reused on any page.
{notes}
See the [repository README](../../README.md) for requirements and how to connect.
"""


def root_readme(projects: list[Project]) -> str:
    rows = "\n".join(f"| {p.core} | [`{p.slug}`]({p.folder}/) | {p.description} |" for p in projects)
    return f"""# Power BI templates

Ready-to-open Power BI projects, grouped by business core. Each project ships with its own local SQLite
database of synthetic data, a Power Query connection that is already configured, and a report whose visuals
are custom HTML, CSS and SVG built by DAX measures.

| Core | Project | What it shows |
| --- | --- | --- |
{rows}

## Layout

```text
<core>/<project>/
├── <project>.pbip              open this in Power BI Desktop
├── <project>.SemanticModel/    tables, relationships, measures (TMDL) and Power Query
├── <project>.Report/           report pages (HTML Content visuals + slicers)
├── data/<project>.sqlite       local database
├── connection.pq               the M connection script
└── README.md
tools/                          generator that rebuilds every project
scripts/set-local-path.ps1      points every project at this clone
```

## Requirements

1. **Power BI Desktop** (Microsoft Store or download), recent enough to open Power BI Projects (`.pbip`) with TMDL.
   If a project does not open, enable *Options → Preview features → Power BI Project (.pbip) save option* and
   *Store semantic model using TMDL format*.
2. **SQLite ODBC driver**: install the 64-bit *SQLite ODBC Driver* (`sqliteodbc_w64.exe`) from
   <http://www.ch-werner.de/sqliteodbc/>. The connection uses the driver name `{ODBC_DRIVER}`.
3. **HTML Content** visual: reports reference it from AppSource; Power BI Desktop offers to add it the first
   time a report opens (sign-in required for AppSource visuals).

## Connect

Every project reads its database through three Power Query items in the model (copied in `connection.pq`):

- `ProjectFolder`: parameter with the project folder on your machine;
- `SQLiteTable(name)`: loads one table through the ODBC driver; every model table uses it;
- `SQLiteQuery(sql)`: runs any SQL against the same database.

The parameter defaults to `C:\\pbi-templates\\<core>\\<project>`. Either clone the repository to
`C:\\pbi-templates`, or run once from the repository root:

```powershell
.\\scripts\\set-local-path.ps1
```

It rewrites `ProjectFolder` in every project to this clone. Those edits are local, so don't commit them
(`git restore .` puts the defaults back). Then open a `.pbip`, choose **Refresh**, and accept the ODBC
connection with *Default or Custom* credentials (no user or password).

## Custom HTML reports

Built-in charts are replaced by measures in the `HTML` folder of the `Medidas` table. Each one returns a full
HTML fragment: shared CSS, KPI cards, bars, donuts, time series and maps drawn in SVG. Slicers stay native
Power BI visuals, so filters keep working and every HTML measure reacts to them. The HTML Content visual
renders HTML and CSS (including hover titles and CSS animation) but strips `<script>`, so the reports use no
JavaScript.

The components are in `tools/templating/html.py`; reuse them to add a visual to any project.

## Rebuild

```powershell
python tools/build.py              # every project
python tools/build.py agro/resultado_desmama
```

The data is synthetic and seeded, so rebuilding produces the same files. To add a project, write a builder in
`tools/projects/<core>.py` and list it in `tools/build.py`.
"""


def build(project: Project) -> None:
    root = ROOT / project.core / project.slug
    for generated in (f"{project.slug}.SemanticModel/definition", f"{project.slug}.Report"):
        shutil.rmtree(root / generated, ignore_errors=True)
    root.mkdir(parents=True, exist_ok=True)
    write_sqlite(project, root / "data" / f"{project.slug}.sqlite")
    write_semantic_model(project, root)
    write_report(project, root)
    write_pbip(project, root)
    write_connection_script(project, root)
    (root / "README.md").write_text(project_readme(project), encoding="utf-8")
    print(f"built {project.folder}: " + ", ".join(f"{t.name}={len(t.rows)}" for t in project.tables))


def main(selected: list[str]) -> None:
    projects = [builder() for builder in BUILDERS]
    for project in projects:
        if not selected or project.folder in selected:
            build(project)
    (ROOT / "README.md").write_text(root_readme(projects), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
