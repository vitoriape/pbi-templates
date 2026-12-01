# Power BI templates

Report templates grouped by business core. Every project ships the same report twice, reading the same local
SQLite database of synthetic data:

- **Power BI**: a Power BI Project (`.pbip`) with native visuals, a theme in the core's colours, a calendar table and
  a Power Query connection that is already configured;
- **Web app**: a self-contained web application that runs in the browser from a small local server (Python, no
  packages), with the same pages, filters and numbers, light and dark themes.

**Cores:** [Agro](#agro) · [Departamento Pessoal](#departamento-pessoal) · [Obra](#obra) · [Vendas](#vendas)

<details>
<summary><strong>Getting started</strong></summary>

**Web app**

1. Python 3.10 or later.
2. `python models/<core>/<project>/web/server.py`: the report opens at `http://127.0.0.1:8050` (the next free port
   if that one is taken). `--port` picks another port and `--no-browser` skips opening the browser.

**Power BI**

1. Power BI Desktop, recent enough to open Power BI Projects (`.pbip`). If a project does not open, enable
   *Options → Preview features → Power BI Project (.pbip) save option* and *Store semantic model using TMDL format*.
2. The 64-bit *SQLite ODBC Driver* (`sqliteodbc_w64.exe`) from <http://www.ch-werner.de/sqliteodbc/>; connections use
   the driver name `SQLite3 ODBC Driver`.
3. Run `powerbi/set-path.ps1` once (right-click → *Run with PowerShell*). It writes the project folder into the
   `ProjectFolder` parameter; that change is local to your machine, so don't commit it.
4. Open `powerbi/<project>.pbip`, choose **Refresh** and accept the ODBC connection with *Default or Custom* credentials.

</details>

<details>
<summary><strong>What's in a project folder</strong></summary>

```text
models/<core>/<project>/
├── data/<project>.sqlite          synthetic data, read by both versions
├── powerbi/
│   ├── <project>.pbip             open in Power BI Desktop (File → Save as converts it to .pbix)
│   ├── <project>.SemanticModel/   tables, relationships, measures and Power Query (TMDL)
│   ├── <project>.Report/          report pages and theme
│   ├── connection.pq              the Power Query (M) connection script
│   └── set-path.ps1               points the connection at this project folder
├── web/
│   ├── server.py                  local server: page, filters and queries
│   ├── report.json                pages, visuals, filters and the SQL behind each visual
│   └── index.html, app.js, styles.css
└── images/                        web app screenshots
```

- **Connection (Power BI):** `ProjectFolder` (parameter), `SQLiteTable(name)` (loads one table; every model table
  uses it) and `SQLiteQuery(sql)` (any SQL against the same database). The same code is in `connection.pq`.
- **Calendar (Power BI):** every model has a `calendario` table built in DAX, covering whole years from the first to the
  last date of the project's data, marked as the date table.
- **Filters (web):** `report.json` declares filtered views of the database; a filter narrows the view it belongs to and
  everything that depends on it, the same way slicers propagate through the model relationships. The server opens the
  database read-only and only runs the queries in `report.json`.
- **Colours:** each core has its own palette, used by both the Power BI theme and the web app.

</details>


### Agro

<details>
<summary><strong>Resultado da Desmama</strong> · Weaning results: herd size, calves sold at weaning, revenue against target, average weight and losses.</summary>

<br>

**Folder:** [`models/agro/resultado_desmama/`](models/agro/resultado_desmama/) · **Filters:** Ano, Raça, Sexo, Manejo

| Version | Open it |
| --- | --- |
| Web app | `python models/agro/resultado_desmama/web/server.py` |
| Power BI | run `models/agro/resultado_desmama/powerbi/set-path.ps1`, then open `powerbi/resultado_desmama.pbip` |

<details open>
<summary>Visão geral</summary>

<img src="models/agro/resultado_desmama/images/1-visao-geral.png" alt="Resultado da Desmama: Visão geral" width="100%">

</details>
<details>
<summary>Manejo</summary>

<img src="models/agro/resultado_desmama/images/2-manejo.png" alt="Resultado da Desmama: Manejo" width="100%">

</details>

<details>
<summary>Data model</summary>

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | calculated (DAX) | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_rebanho` | 960 | `id_animal`, `brinco`, `raca`, `sexo`, `manejo`, `nascimento`, `valor_aquisicao` |
| `tb_desmame` | 912 | `id_animal`, `previsao_desmame`, `data_venda`, `peso_venda`, `preco_kg`, `valor_venda` |
| `tb_baixas` | 48 | `id_animal`, `data`, `causa` |

**Relationships:** `tb_desmame.id_animal` → `tb_rebanho.id_animal`, `tb_baixas.id_animal` → `tb_rebanho.id_animal`, `tb_desmame.data_venda` → `calendario.data`, `tb_baixas.data` → `calendario.data`

**Measures:** `rebanho`, `desmamados`, `faturamento`, `meta_faturamento`, `peso_medio`, `preco_medio_kg`, `baixas`, `mortalidade`, `meta_desmame`

</details>

</details>

<details>
<summary><strong>Cotações da Arroba</strong> · Cattle price tracking: daily arroba indicator in BRL and USD, exchange rate and weekly regional prices by category.</summary>

<br>

**Folder:** [`models/agro/cotacoes_arroba/`](models/agro/cotacoes_arroba/) · **Filters:** Ano, Categoria

| Version | Open it |
| --- | --- |
| Web app | `python models/agro/cotacoes_arroba/web/server.py` |
| Power BI | run `models/agro/cotacoes_arroba/powerbi/set-path.ps1`, then open `powerbi/cotacoes_arroba.pbip` |

<details open>
<summary>Cotações</summary>

<img src="models/agro/cotacoes_arroba/images/1-cotacoes.png" alt="Cotações da Arroba: Cotações" width="100%">

</details>

<details>
<summary>Data model</summary>

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | calculated (DAX) | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_indicador` | 523 | `data`, `vlr_real`, `vlr_dolar` |
| `tb_cambio` | 523 | `data`, `vlr_atual` |
| `tb_regional` | 420 | `data`, `tipo`, `vlr_minimo`, `vlr_medio`, `vlr_maximo` |

**Relationships:** `tb_indicador.data` → `calendario.data`, `tb_cambio.data` → `calendario.data`, `tb_regional.data` → `calendario.data`

**Measures:** `arroba_atual`, `arroba_atual_usd`, `dolar_atual`, `arroba_media`, `dolar_medio`, `arroba_inicial`, `variacao_periodo`, `regional_minimo`, `regional_medio`, `regional_maximo`

</details>

</details>

<details>
<summary><strong>Inventário Bovino</strong> · Herd inventory: head count and animal units by property, category, breed and ownership regime, with stocking rate.</summary>

<br>

**Folder:** [`models/agro/inventario_bovino/`](models/agro/inventario_bovino/) · **Filters:** Propriedade, Regime, Categoria

| Version | Open it |
| --- | --- |
| Web app | `python models/agro/inventario_bovino/web/server.py` |
| Power BI | run `models/agro/inventario_bovino/powerbi/set-path.ps1`, then open `powerbi/inventario_bovino.pbip` |

<details open>
<summary>Inventário</summary>

<img src="models/agro/inventario_bovino/images/1-inventario.png" alt="Inventário Bovino: Inventário" width="100%">

</details>

<details>
<summary>Data model</summary>

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | calculated (DAX) | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_propriedades` | 4 | `propriedade`, `area_ha` |
| `tb_bovinos` | 2,600 | `id_animal`, `propriedade`, `regime`, `categoria`, `raca`, `sexo`, `peso_kg`, `ua` |
| `tb_inventario_mensal` | 96 | `data`, `propriedade`, `cabecas`, `ua` |

**Relationships:** `tb_bovinos.propriedade` → `tb_propriedades.propriedade`, `tb_inventario_mensal.propriedade` → `tb_propriedades.propriedade`, `tb_inventario_mensal.data` → `calendario.data`

**Measures:** `cabecas`, `ua_total`, `area_total`, `lotacao`, `pct_parceria`, `peso_medio`, `cabecas_mensal`

</details>

</details>

<details>
<summary><strong>Resultado da Estação de Monta</strong> · Breeding-season results: cows exposed, pregnancy rate by protocol and category, calvings and birth weight.</summary>

<br>

**Folder:** [`models/agro/resultado_estacao/`](models/agro/resultado_estacao/) · **Filters:** Estação, Raça, Categoria

| Version | Open it |
| --- | --- |
| Web app | `python models/agro/resultado_estacao/web/server.py` |
| Power BI | run `models/agro/resultado_estacao/powerbi/set-path.ps1`, then open `powerbi/resultado_estacao.pbip` |

<details open>
<summary>Estação</summary>

<img src="models/agro/resultado_estacao/images/1-estacao.png" alt="Resultado da Estação de Monta: Estação" width="100%">

</details>

<details>
<summary>Data model</summary>

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | calculated (DAX) | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_estacoes` | 2 | `estacao`, `inicio`, `fim` |
| `tb_matrizes` | 1,100 | `id_matriz`, `categoria`, `raca`, `lote`, `escore_corporal` |
| `tb_estacao` | 1,943 | `id_matriz`, `estacao`, `protocolo`, `data_inicio`, `data_diagnostico`, `diagnostico` |
| `tb_partos` | 1,371 | `id_matriz`, `estacao`, `data_parto`, `sexo_bezerro`, `peso_nascer`, `situacao` |

**Relationships:** `tb_estacao.id_matriz` → `tb_matrizes.id_matriz`, `tb_partos.id_matriz` → `tb_matrizes.id_matriz`, `tb_estacao.estacao` → `tb_estacoes.estacao`, `tb_partos.estacao` → `tb_estacoes.estacao`, `tb_partos.data_parto` → `calendario.data`

**Measures:** `expostas`, `prenhes`, `taxa_prenhez`, `partos`, `nascidos_vivos`, `taxa_natalidade`, `peso_nascer`

</details>

</details>


### Departamento Pessoal

<details>
<summary><strong>Headcount</strong> · People analytics: headcount over time, hires and exits, turnover, salaries and workforce profile by unit.</summary>

<br>

**Folder:** [`models/dp/headcount/`](models/dp/headcount/) · **Filters:** Ano, Unidade, Centro de resultado

| Version | Open it |
| --- | --- |
| Web app | `python models/dp/headcount/web/server.py` |
| Power BI | run `models/dp/headcount/powerbi/set-path.ps1`, then open `powerbi/headcount.pbip` |

<details open>
<summary>Headcount</summary>

<img src="models/dp/headcount/images/1-headcount.png" alt="Headcount: Headcount" width="100%">

</details>
<details>
<summary>Quadro de pessoal</summary>

<img src="models/dp/headcount/images/2-quadro-de-pessoal.png" alt="Headcount: Quadro de pessoal" width="100%">

</details>

<details>
<summary>Data model</summary>

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | calculated (DAX) | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_colaboradores` | 720 | `matricula`, `unidade`, `centro_resultado`, `cargo_grupo`, `sexo`, `data_nascimento`, `data_admissao`, `data_desligamento`, `motivo_desligamento`, `vinculo`, `escolaridade`, `salario`, `pcd`, `faixa_etaria`, `faixa_tempo_casa` |

**Relationships:** none

**Measures:** `headcount`, `admissoes`, `desligamentos`, `turnover`, `folha_mensal`, `salario_medio`, `pct_feminino`, `pcd`

> Headcount is measured at the last date of the selected period; the calendar is not related to the employee table, so each measure reads the period dates itself.

</details>

</details>


### Obra

<details>
<summary><strong>Folha de Obra</strong> · Construction-site payroll: weekly labour cost, overtime and site expenses by project, cost centre, role and payment type.</summary>

<br>

**Folder:** [`models/obra/folha_de_obra/`](models/obra/folha_de_obra/) · **Filters:** Ano, Projeto, Centro de custos, Pagamento

| Version | Open it |
| --- | --- |
| Web app | `python models/obra/folha_de_obra/web/server.py` |
| Power BI | run `models/obra/folha_de_obra/powerbi/set-path.ps1`, then open `powerbi/folha_de_obra.pbip` |

<details open>
<summary>Geral</summary>

<img src="models/obra/folha_de_obra/images/1-geral.png" alt="Folha de Obra: Geral" width="100%">

</details>
<details>
<summary>Detalhamento</summary>

<img src="models/obra/folha_de_obra/images/2-detalhamento.png" alt="Folha de Obra: Detalhamento" width="100%">

</details>

<details>
<summary>Data model</summary>

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | calculated (DAX) | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_folha` | 9,512 | `id_lancamento`, `semana`, `periodo`, `projeto`, `centro_custos`, `cc_superior`, `funcao`, `tipo_pagamento`, `colaborador`, `dias_trabalhados`, `custo_diaria`, `total_diaria`, `hora_extra`, `alimentacao`, `combustivel`, `material`, `impostos`, `outros`, `total` |

**Relationships:** `tb_folha.semana` → `calendario.data`

**Measures:** `total_geral`, `mao_de_obra`, `demais_custos`, `dias_trabalhados`, `custo_medio_dia`, `colaboradores`, `material`, `alimentacao`, `combustivel`, `impostos`, `hora_extra`

</details>

</details>

<details>
<summary><strong>Loteamento</strong> · Land subdivision sales: lot map coloured by status, sales value (VGV) by month, block and zone.</summary>

<br>

**Folder:** [`models/obra/loteamento/`](models/obra/loteamento/) · **Filters:** Zona, Situação, Quadra

| Version | Open it |
| --- | --- |
| Web app | `python models/obra/loteamento/web/server.py` |
| Power BI | run `models/obra/loteamento/powerbi/set-path.ps1`, then open `powerbi/loteamento.pbip` |

<details open>
<summary>Loteamento</summary>

<img src="models/obra/loteamento/images/1-loteamento.png" alt="Loteamento: Loteamento" width="100%">

</details>

<details>
<summary>Data model</summary>

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | calculated (DAX) | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_lotes` | 240 | `lote`, `quadra`, `zona`, `area_m2`, `frente_m`, `valor_m2`, `valor_total`, `status`, `latitude`, `longitude`, `data_venda` |

**Relationships:** `tb_lotes.data_venda` → `calendario.data`

**Measures:** `lotes`, `vendidos`, `disponiveis`, `pct_vendido`, `vgv`, `vgv_vendido`, `area_total`, `valor_m2_medio`, `longitude_media`, `latitude_media`

> The sales chart follows the calendar (sale date), so it only counts sold lots; the map and table show every lot.

</details>

</details>


### Vendas

<details>
<summary><strong>Balanço Anual de Vendas</strong> · Annual sales balance: revenue against monthly store targets, profit and margin, top products and category mix.</summary>

<br>

**Folder:** [`models/vendas/balanco_anual/`](models/vendas/balanco_anual/) · **Filters:** Ano, Loja, Categoria

| Version | Open it |
| --- | --- |
| Web app | `python models/vendas/balanco_anual/web/server.py` |
| Power BI | run `models/vendas/balanco_anual/powerbi/set-path.ps1`, then open `powerbi/balanco_anual.pbip` |

<details open>
<summary>Visão geral</summary>

<img src="models/vendas/balanco_anual/images/1-visao-geral.png" alt="Balanço Anual de Vendas: Visão geral" width="100%">

</details>

<details>
<summary>Data model</summary>

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | calculated (DAX) | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `tb_produtos` | 25 | `id_produto`, `produto`, `categoria`, `preco_lista` |
| `tb_lojas` | 4 | `loja` |
| `tb_vendas` | 7,563 | `id_venda`, `data`, `id_produto`, `loja`, `quantidade`, `faturamento`, `custo` |
| `tb_metas` | 96 | `data`, `loja`, `meta` |

**Relationships:** `tb_vendas.id_produto` → `tb_produtos.id_produto`, `tb_vendas.loja` → `tb_lojas.loja`, `tb_vendas.data` → `calendario.data`, `tb_metas.loja` → `tb_lojas.loja`, `tb_metas.data` → `calendario.data`

**Measures:** `faturamento`, `quantidade`, `custo`, `lucro`, `rentabilidade`, `meta`, `atingimento`, `ticket_medio`

> Targets are set per store and month, so the category filter changes revenue but not the target.

</details>

</details>

<details>
<summary><strong>Análise de Varejo</strong> · Retail analysis on a star schema: net sales, margin and year-over-year change by product, store and region, plus promotions.</summary>

<br>

**Folder:** [`models/vendas/analise_varejo/`](models/vendas/analise_varejo/) · **Filters:** Ano, Categoria, Região, Tipo de loja

| Version | Open it |
| --- | --- |
| Web app | `python models/vendas/analise_varejo/web/server.py` |
| Power BI | run `models/vendas/analise_varejo/powerbi/set-path.ps1`, then open `powerbi/analise_varejo.pbip` |

<details open>
<summary>Visão geral</summary>

<img src="models/vendas/analise_varejo/images/1-visao-geral.png" alt="Análise de Varejo: Visão geral" width="100%">

</details>
<details>
<summary>Promoções</summary>

<img src="models/vendas/analise_varejo/images/2-promocoes.png" alt="Análise de Varejo: Promoções" width="100%">

</details>

<details>
<summary>Data model</summary>

| Table | Rows | Columns |
| --- | ---: | --- |
| `calendario` | calculated (DAX) | `data`, `ano`, `mes_num`, `mes`, `ano_mes_num`, `mes_ano` |
| `d_produtos` | 50 | `id_produto`, `produto`, `subcategoria`, `categoria`, `marca`, `preco_unitario`, `custo_unitario` |
| `d_lojas` | 12 | `id_loja`, `loja`, `tipo_loja`, `cidade`, `estado`, `regiao` |
| `d_promocoes` | 7 | `id_promocao`, `promocao`, `tipo`, `percentual_desconto` |
| `f_vendas` | 21,432 | `data`, `id_produto`, `id_loja`, `id_promocao`, `quantidade`, `preco_unitario`, `custo_unitario`, `valor_bruto`, `desconto`, `valor_liquido`, `custo_total` |

**Relationships:** `f_vendas.id_produto` → `d_produtos.id_produto`, `f_vendas.id_loja` → `d_lojas.id_loja`, `f_vendas.id_promocao` → `d_promocoes.id_promocao`, `f_vendas.data` → `calendario.data`

**Measures:** `vendas_brutas`, `descontos`, `vendas_liquidas`, `custo`, `margem`, `margem_pct`, `unidades`, `preco_medio`, `vendas_ano_anterior`, `vendas_ultimo_ano`, `vendas_ano_base`, `var_ano_anterior`, `pct_promocao`

</details>

</details>

