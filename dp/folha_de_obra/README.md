# Folha de Obra

Construction-site payroll: weekly labour cost, overtime and site expenses by project, cost centre, role and payment type.

| File | What it is |
| --- | --- |
| `folha_de_obra.pbip` | Power BI Project: open it in Power BI Desktop |
| `folha_de_obra.SemanticModel/` | Model in TMDL: tables, relationships, measures and Power Query |
| `folha_de_obra.Report/` | Report pages; every visual is an HTML measure rendered by the *HTML Content* visual |
| `data/folha_de_obra.sqlite` | Local database with synthetic data |
| `connection.pq` | The Power Query (M) connection used by every table |

## Data

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | 731 | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_folha` | 9,512 | `id_lancamento`, `semana`, `periodo`, `projeto`, `centro_custos`, `cc_superior`, `funcao`, `tipo_pagamento`, `colaborador`, `dias_trabalhados`, `custo_diaria`, `total_diaria`, `hora_extra`, `alimentacao`, `combustivel`, `material`, `impostos`, `outros`, `total` |

Relationships:

- `tb_folha.semana` → `calendario.data`

## Report

- **Geral**: `html_mensal`, `html_projeto`, `html_funcao`, `html_pagamento` · slicers: Ano, Projeto, Centro de custos
- **Detalhamento**: `html_centros`, `html_colaboradores` · slicers: Ano, Projeto, Centro de custos

Business measures: `total_geral`, `mao_de_obra`, `demais_custos`, `dias_trabalhados`, `custo_medio_dia`, `colaboradores`, `material`, `alimentacao`, `combustivel`, `impostos`, `hora_extra`.

HTML measures live in the `HTML` display folder of the `Medidas` table and can be reused on any page.

See the [repository README](../../README.md) for requirements and how to connect.
