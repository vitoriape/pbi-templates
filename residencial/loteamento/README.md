# Loteamento

Land subdivision sales: lot map coloured by status, sales value (VGV) by month, block and zone.

| File | What it is |
| --- | --- |
| `loteamento.pbip` | Power BI Project: open it in Power BI Desktop |
| `loteamento.SemanticModel/` | Model in TMDL: tables, relationships, measures and Power Query |
| `loteamento.Report/` | Report pages; every visual is an HTML measure rendered by the *HTML Content* visual |
| `data/loteamento.sqlite` | Local database with synthetic data |
| `connection.pq` | The Power Query (M) connection used by every table |

## Data

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | 731 | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_lotes` | 240 | `lote`, `quadra`, `zona`, `area_m2`, `frente_m`, `valor_m2`, `valor_total`, `status`, `latitude`, `longitude`, `data_venda` |

Relationships:

- `tb_lotes.data_venda` → `calendario.data`

## Report

- **Loteamento**: `html_mapa`, `html_status`, `html_vendas`, `html_quadras` · slicers: Zona, Situação, Quadra

Business measures: `lotes`, `vendidos`, `disponiveis`, `pct_vendido`, `vgv`, `vgv_vendido`, `area_total`, `valor_m2_medio`.

HTML measures live in the `HTML` display folder of the `Medidas` table and can be reused on any page.

> The sales chart follows the calendar (sale date), so it only counts sold lots; the map and table show every lot.

See the [repository README](../../README.md) for requirements and how to connect.
