# Inventário Bovino

Herd inventory: head count and animal units by property, category, breed and ownership regime, with stocking rate.

| File | What it is |
| --- | --- |
| `inventario_bovino.pbip` | Power BI Project: open it in Power BI Desktop |
| `inventario_bovino.SemanticModel/` | Model in TMDL: tables, relationships, measures and Power Query |
| `inventario_bovino.Report/` | Report pages; every visual is an HTML measure rendered by the *HTML Content* visual |
| `data/inventario_bovino.sqlite` | Local database with synthetic data |
| `connection.pq` | The Power Query (M) connection used by every table |

## Data

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | 731 | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_propriedades` | 4 | `propriedade`, `area_ha` |
| `tb_bovinos` | 2,600 | `id_animal`, `propriedade`, `regime`, `categoria`, `raca`, `sexo`, `peso_kg`, `ua` |
| `tb_inventario_mensal` | 96 | `data`, `propriedade`, `cabecas`, `ua` |

Relationships:

- `tb_bovinos.propriedade` → `tb_propriedades.propriedade`
- `tb_inventario_mensal.propriedade` → `tb_propriedades.propriedade`
- `tb_inventario_mensal.data` → `calendario.data`

## Report

- **Inventário**: `html_categoria`, `html_raca`, `html_propriedades`, `html_evolucao` · slicers: Propriedade, Regime

Business measures: `cabecas`, `ua_total`, `area_total`, `lotacao`, `pct_parceria`, `peso_medio`, `cabecas_mensal`.

HTML measures live in the `HTML` display folder of the `Medidas` table and can be reused on any page.

See the [repository README](../../README.md) for requirements and how to connect.
