# Resultado da Desmama

Weaning results: herd size, calves sold at weaning, revenue against target, average weight and losses.

| File | What it is |
| --- | --- |
| `resultado_desmama.pbip` | Power BI Project: open it in Power BI Desktop |
| `resultado_desmama.SemanticModel/` | Model in TMDL: tables, relationships, measures and Power Query |
| `resultado_desmama.Report/` | Report pages; every visual is an HTML measure rendered by the *HTML Content* visual |
| `data/resultado_desmama.sqlite` | Local database with synthetic data |
| `connection.pq` | The Power Query (M) connection used by every table |

## Data

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | 731 | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_rebanho` | 960 | `id_animal`, `brinco`, `raca`, `sexo`, `manejo`, `nascimento`, `valor_aquisicao` |
| `tb_desmame` | 912 | `id_animal`, `previsao_desmame`, `data_venda`, `peso_venda`, `preco_kg`, `valor_venda` |
| `tb_baixas` | 48 | `id_animal`, `data`, `causa` |

Relationships:

- `tb_desmame.id_animal` → `tb_rebanho.id_animal`
- `tb_baixas.id_animal` → `tb_rebanho.id_animal`
- `tb_desmame.data_venda` → `calendario.data`
- `tb_baixas.data` → `calendario.data`

## Report

- **Visão geral**: `html_faturamento_mensal`, `html_metas`, `html_raca`, `html_baixas` · slicers: Ano, Raça, Sexo
- **Manejo**: `html_peso_manejo`, `html_raca` · slicers: Ano, Manejo

Business measures: `rebanho`, `desmamados`, `faturamento`, `meta_faturamento`, `peso_medio`, `preco_medio_kg`, `baixas`, `mortalidade`, `meta_desmame`.

HTML measures live in the `HTML` display folder of the `Medidas` table and can be reused on any page.

See the [repository README](../../README.md) for requirements and how to connect.
