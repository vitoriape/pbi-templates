# Resultado da Estação de Monta

Breeding-season results: cows exposed, pregnancy rate by protocol and category, calvings and birth weight.

| File | What it is |
| --- | --- |
| `resultado_estacao.pbip` | Power BI Project: open it in Power BI Desktop |
| `resultado_estacao.SemanticModel/` | Model in TMDL: tables, relationships, measures and Power Query |
| `resultado_estacao.Report/` | Report pages; every visual is an HTML measure rendered by the *HTML Content* visual |
| `data/resultado_estacao.sqlite` | Local database with synthetic data |
| `connection.pq` | The Power Query (M) connection used by every table |

## Data

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | 792 | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_estacoes` | 2 | `estacao`, `inicio`, `fim` |
| `tb_matrizes` | 1,100 | `id_matriz`, `categoria`, `raca`, `lote`, `escore_corporal` |
| `tb_estacao` | 1,943 | `id_matriz`, `estacao`, `protocolo`, `data_inicio`, `data_diagnostico`, `diagnostico` |
| `tb_partos` | 1,371 | `id_matriz`, `estacao`, `data_parto`, `sexo_bezerro`, `peso_nascer`, `situacao` |

Relationships:

- `tb_estacao.id_matriz` → `tb_matrizes.id_matriz`
- `tb_partos.id_matriz` → `tb_matrizes.id_matriz`
- `tb_estacao.estacao` → `tb_estacoes.estacao`
- `tb_partos.estacao` → `tb_estacoes.estacao`
- `tb_partos.data_parto` → `calendario.data`

## Report

- **Estação**: `html_protocolo`, `html_categoria`, `html_partos`, `html_lotes` · slicers: Estação, Raça

Business measures: `expostas`, `prenhes`, `taxa_prenhez`, `partos`, `nascidos_vivos`, `taxa_natalidade`, `peso_nascer`, `meta_prenhez`.

HTML measures live in the `HTML` display folder of the `Medidas` table and can be reused on any page.

See the [repository README](../../README.md) for requirements and how to connect.
