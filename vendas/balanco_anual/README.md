# Balanço Anual de Vendas

Annual sales balance: revenue against monthly store targets, profit and margin, top products and category mix.

| File | What it is |
| --- | --- |
| `balanco_anual.pbip` | Power BI Project: open it in Power BI Desktop |
| `balanco_anual.SemanticModel/` | Model in TMDL: tables, relationships, measures and Power Query |
| `balanco_anual.Report/` | Report pages; every visual is an HTML measure rendered by the *HTML Content* visual |
| `data/balanco_anual.sqlite` | Local database with synthetic data |
| `connection.pq` | The Power Query (M) connection used by every table |

## Data

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | 731 | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_produtos` | 25 | `id_produto`, `produto`, `categoria`, `preco_lista` |
| `tb_lojas` | 4 | `loja` |
| `tb_vendas` | 7,563 | `id_venda`, `data`, `id_produto`, `loja`, `quantidade`, `faturamento`, `custo` |
| `tb_metas` | 96 | `data`, `loja`, `meta` |

Relationships:

- `tb_vendas.id_produto` → `tb_produtos.id_produto`
- `tb_vendas.loja` → `tb_lojas.loja`
- `tb_vendas.data` → `calendario.data`
- `tb_metas.loja` → `tb_lojas.loja`
- `tb_metas.data` → `calendario.data`

## Report

- **Visão geral**: `html_mensal`, `html_produtos`, `html_categorias`, `html_lojas` · slicers: Ano, Loja, Categoria

Business measures: `faturamento`, `quantidade`, `custo`, `lucro`, `rentabilidade`, `meta`, `atingimento`, `ticket_medio`.

HTML measures live in the `HTML` display folder of the `Medidas` table and can be reused on any page.

> Targets are set per store and month, so the category slicer filters revenue but not the target.

See the [repository README](../../README.md) for requirements and how to connect.
