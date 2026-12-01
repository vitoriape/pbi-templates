# Power BI templates

Ready-to-open Power BI projects, grouped by business core. Each project ships with its own local SQLite
database of synthetic data, a Power Query connection that is already configured, and a report whose visuals
are custom HTML, CSS and SVG built by DAX measures.

| Core | Project | What it shows |
| --- | --- | --- |
| agro | [`resultado_desmama`](agro/resultado_desmama/) | Weaning results: herd size, calves sold at weaning, revenue against target, average weight and losses. |
| agro | [`cotacoes_arroba`](agro/cotacoes_arroba/) | Cattle price tracking: daily arroba indicator in BRL and USD, exchange rate and weekly regional prices by category. |
| agro | [`inventario_bovino`](agro/inventario_bovino/) | Herd inventory: head count and animal units by property, category, breed and ownership regime, with stocking rate. |
| agro | [`resultado_estacao`](agro/resultado_estacao/) | Breeding-season results: cows exposed, pregnancy rate by protocol and category, calvings and birth weight. |
| dp | [`headcount`](dp/headcount/) | People analytics: headcount over time, hires and exits, turnover, salaries and workforce profile by unit. |
| dp | [`folha_de_obra`](dp/folha_de_obra/) | Construction-site payroll: weekly labour cost, overtime and site expenses by project, cost centre, role and payment type. |
| residencial | [`loteamento`](residencial/loteamento/) | Land subdivision sales: lot map coloured by status, sales value (VGV) by month, block and zone. |
| vendas | [`balanco_anual`](vendas/balanco_anual/) | Annual sales balance: revenue against monthly store targets, profit and margin, top products and category mix. |
| vendas | [`analise_varejo`](vendas/analise_varejo/) | Retail analysis on a star schema: net sales, margin and year-over-year change by product, store and region, plus promotions. |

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
   <http://www.ch-werner.de/sqliteodbc/>. The connection uses the driver name `SQLite3 ODBC Driver`.
3. **HTML Content** visual: reports reference it from AppSource; Power BI Desktop offers to add it the first
   time a report opens (sign-in required for AppSource visuals).

## Connect

Every project reads its database through three Power Query items in the model (copied in `connection.pq`):

- `ProjectFolder`: parameter with the project folder on your machine;
- `SQLiteTable(name)`: loads one table through the ODBC driver; every model table uses it;
- `SQLiteQuery(sql)`: runs any SQL against the same database.

The parameter defaults to `C:\pbi-templates\<core>\<project>`. Either clone the repository to
`C:\pbi-templates`, or run once from the repository root:

```powershell
.\scripts\set-local-path.ps1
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
