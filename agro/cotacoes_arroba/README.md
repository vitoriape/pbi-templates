# Cotações da Arroba

Cattle price tracking: daily arroba indicator in BRL and USD, exchange rate and weekly regional prices by category.

| File | What it is |
| --- | --- |
| `cotacoes_arroba.pbip` | Power BI Project: open it in Power BI Desktop |
| `cotacoes_arroba.SemanticModel/` | Model in TMDL: tables, relationships, measures and Power Query |
| `cotacoes_arroba.Report/` | Report pages; every visual is an HTML measure rendered by the *HTML Content* visual |
| `data/cotacoes_arroba.sqlite` | Local database with synthetic data |
| `connection.pq` | The Power Query (M) connection used by every table |

## Data

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | 731 | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_indicador` | 523 | `data`, `vlr_real`, `vlr_dolar` |
| `tb_cambio` | 523 | `data`, `vlr_atual` |
| `tb_regional` | 420 | `data`, `tipo`, `vlr_minimo`, `vlr_medio`, `vlr_maximo` |

Relationships:

- `tb_indicador.data` → `calendario.data`
- `tb_cambio.data` → `calendario.data`
- `tb_regional.data` → `calendario.data`

## Report

- **Cotações**: `html_arroba`, `html_dolar`, `html_tipos`, `html_faixas` · slicers: Ano, Categoria

Business measures: `arroba_atual`, `arroba_atual_usd`, `dolar_atual`, `arroba_media`, `arroba_media_usd`, `dolar_medio`, `arroba_inicial`, `variacao_periodo`, `regional_minimo`, `regional_medio`, `regional_maximo`.

HTML measures live in the `HTML` display folder of the `Medidas` table and can be reused on any page.

See the [repository README](../../README.md) for requirements and how to connect.
