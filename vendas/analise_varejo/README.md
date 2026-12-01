# Análise de Varejo

Retail analysis on a star schema: net sales, margin and year-over-year change by product, store and region, plus promotions.

| File | What it is |
| --- | --- |
| `analise_varejo.pbip` | Power BI Project: open it in Power BI Desktop |
| `analise_varejo.SemanticModel/` | Model in TMDL: tables, relationships, measures and Power Query |
| `analise_varejo.Report/` | Report pages; every visual is an HTML measure rendered by the *HTML Content* visual |
| `data/analise_varejo.sqlite` | Local database with synthetic data |
| `connection.pq` | The Power Query (M) connection used by every table |

## Data

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | 731 | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `d_produtos` | 50 | `id_produto`, `produto`, `subcategoria`, `categoria`, `marca`, `preco_unitario`, `custo_unitario` |
| `d_lojas` | 12 | `id_loja`, `loja`, `tipo_loja`, `cidade`, `estado`, `regiao` |
| `d_promocoes` | 7 | `id_promocao`, `promocao`, `tipo`, `percentual_desconto` |
| `f_vendas` | 21,432 | `data`, `id_produto`, `id_loja`, `id_promocao`, `quantidade`, `preco_unitario`, `custo_unitario`, `valor_bruto`, `desconto`, `valor_liquido`, `custo_total` |

Relationships:

- `f_vendas.id_produto` → `d_produtos.id_produto`
- `f_vendas.id_loja` → `d_lojas.id_loja`
- `f_vendas.id_promocao` → `d_promocoes.id_promocao`
- `f_vendas.data` → `calendario.data`

## Report

- **Visão geral**: `html_mensal`, `html_categorias`, `html_regioes`, `html_produtos` · slicers: Ano, Categoria, Região
- **Promoções**: `html_promocoes`, `html_tipos_promo`, `html_promo_tabela` · slicers: Ano, Categoria, Região

Business measures: `vendas_brutas`, `descontos`, `vendas_liquidas`, `custo`, `margem`, `margem_pct`, `unidades`, `preco_medio`, `vendas_ano_anterior`, `var_ano_anterior`, `pct_promocao`.

HTML measures live in the `HTML` display folder of the `Medidas` table and can be reused on any page.

See the [repository README](../../README.md) for requirements and how to connect.
