# Headcount

People analytics: headcount over time, hires and exits, turnover, salaries and workforce profile by unit.

| File | What it is |
| --- | --- |
| `headcount.pbip` | Power BI Project: open it in Power BI Desktop |
| `headcount.SemanticModel/` | Model in TMDL: tables, relationships, measures and Power Query |
| `headcount.Report/` | Report pages; every visual is an HTML measure rendered by the *HTML Content* visual |
| `data/headcount.sqlite` | Local database with synthetic data |
| `connection.pq` | The Power Query (M) connection used by every table |

## Data

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | 1,096 | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_colaboradores` | 720 | `matricula`, `unidade`, `centro_resultado`, `cargo_grupo`, `sexo`, `data_nascimento`, `data_admissao`, `data_desligamento`, `motivo_desligamento`, `vinculo`, `escolaridade`, `salario`, `pcd`, `faixa_etaria`, `faixa_tempo_casa` |

Relationships:

- none

## Report

- **Headcount**: `html_evolucao`, `html_movimentacao`, `html_centro`, `html_vinculo` · slicers: Ano, Unidade, Centro de resultado
- **Quadro de pessoal**: `html_cargo`, `html_idade`, `html_tempo_casa`, `html_unidades` · slicers: Ano, Unidade, Centro de resultado

Business measures: `headcount`, `admissoes`, `desligamentos`, `turnover`, `folha_mensal`, `salario_medio`, `pct_feminino`, `pcd`.

HTML measures live in the `HTML` display folder of the `Medidas` table and can be reused on any page.

> Headcount is measured at the last date of the selected period; the calendar is not related to the employee table, so each measure reads the period dates itself.

See the [repository README](../../README.md) for requirements and how to connect.
