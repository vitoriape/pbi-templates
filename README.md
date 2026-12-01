# Power BI Templates <img src="assets/logo.svg" height="48" align="right" alt="Power BI Templates"/>

![Project](https://img.shields.io/badge/project-pbi--templates-475569?style=flat-square&logo=github&logoColor=white) ![Power BI](https://img.shields.io/badge/Power_BI-PBIP_%2B_TMDL-F2C811?logo=powerbi&logoColor=black) ![Custom](https://img.shields.io/badge/custom-HTML_%2B_CSS_%2B_JS-E34F26?logo=html5&logoColor=white) ![Server](https://img.shields.io/badge/server-Python-3776AB?logo=python&logoColor=white) ![Banco](https://img.shields.io/badge/banco-SQLite-003B57?logo=sqlite&logoColor=white)

<details>
<summary><strong>☰ Index</strong></summary>

- [About](#about)
- [Architecture](#architecture)
- [Getting Started](#getting-started)
- [Structure](#structure)
- [Agro](#agro)
- [Departamento Pessoal](#departamento-pessoal)
- [Obra](#obra)
- [Vendas](#vendas)
- [Shopping Center](#shopping-center)
- [Corporativo](#corporativo)

</details>

## About

Report templates grouped by business core. Every project ships the same report in two versions that read the same
local SQLite database of synthetic data:

- **Power BI**: a Power BI Project (`.pbip`) with native visuals, a theme in the core's colours, a DAX calendar table
  and a Power Query connection already configured.
- **Custom**: a report written in HTML, CSS and JavaScript that runs in the browser from a small local server, with the
  same pages, filters and numbers, in light and dark themes.

Every page tells its story in the same order: the **KPIs** that matter now, **Destaques** (a headline and three or four
insights written from the data, each marked on target or needing attention), then numbered sections that answer
*where we are*, *why* and *where to act* (exceptions and actionable lists). In Power BI the insights are DAX text measures
in the `Insights` folder.

Reports follow three frames, chosen by who reads them:

| Frame | For | Look |
| --- | --- | --- |
| **Operacional** | Teams that run the operation day to day | Banner and filter band, white canvas, dense sections divided by rules, data labels |
| **Resultado** | Managers following results | Executive header, KPI cards with icons, outlined cards on a dark canvas |
| **Painel** | Area managers | Side panel with the filters, light canvas, cards with underlined titles |

| Core | Report | Frame | Pages | Tables |
| --- | --- | --- | ---: | --- |
| Agro | Resultado da Desmama | Operacional | 2 | tb_rebanho, tb_desmame, tb_baixas |
| Agro | Cotações da Arroba | Operacional | 1 | tb_indicador, tb_cambio, tb_regional |
| Agro | Inventário Bovino | Operacional | 1 | tb_propriedades, tb_bovinos, tb_inventario_mensal |
| Agro | Resultado da Estação de Monta | Operacional | 1 | tb_estacoes, tb_matrizes, tb_estacao, tb_partos |
| Departamento Pessoal | Headcount | Painel | 2 | tb_colaboradores |
| Obra | Folha de Obra | Operacional | 2 | tb_folha |
| Obra | Loteamento | Resultado | 2 | tb_lotes, tb_areas, tb_loteamentos, tb_vendas, tb_recebiveis |
| Vendas | Balanço Anual de Vendas | Painel | 1 | tb_produtos, tb_lojas, tb_vendas, tb_metas |
| Vendas | Análise de Varejo | Painel | 2 | d_produtos, d_lojas, d_promocoes, f_vendas |
| Shopping Center | Resultado do Shopping | Resultado | 1 | tb_lojistas, tb_resultado, tb_cobranca, tb_consumo |
| Shopping Center | Público do Wi-Fi | Painel | 1 | tb_areas, tb_acessos |
| Shopping Center | Ordens de Serviço | Operacional | 2 | tb_os, tb_os_autorizados |
| Corporativo | Atendimentos | Painel | 1 | tb_atendimentos, tb_contato_inicial, tb_interacoes_ia, tb_servicos, tb_atendimento_humano, tb_contato_final, tb_avaliacoes |
| Corporativo | Demonstrativo de Resultado | Resultado | 1 | tb_caixa |

## Architecture

```mermaid
flowchart LR
    DB[("data/&lt;project&gt;.sqlite")] -->|SQLite ODBC driver| PQ["Power Query · connection.pq"]
    PQ --> SM["Semantic model · TMDL"] --> PBI["Power BI report · .pbip"]
    DB -->|read-only| SRV["custom/server.py"]
    SRV -->|"report.json queries"| UI["Custom report · browser"]
```

- **Power BI** loads every table through `SQLiteTable(name)`, which reads the database path from the `ProjectFolder`
  parameter. `SQLiteQuery(sql)` runs any SQL against the same file.
- **Custom** asks the server for each page. The server runs only the queries declared in `report.json`, over filtered
  views that follow the model relationships, so a filter reaches the same tables a slicer would.
- **Colours** come from the business core and are shared by the Power BI theme and the custom report.

## Getting Started

**Custom**

1. Python 3.10 or later.
2. `python models/<core>/<project>/custom/server.py` opens the report at `http://127.0.0.1:8050` (or the next free
   port). `--port` picks another port and `--no-browser` skips opening the browser. The lot map loads its base layers
   from the internet.

**Power BI**

1. Power BI Desktop, recent enough to open Power BI Projects (`.pbip`). If a project does not open, enable
   *Options → Preview features → Power BI Project (.pbip) save option* and *Store semantic model using TMDL format*.
2. The 64-bit *SQLite ODBC Driver* (`sqliteodbc_w64.exe`) from <http://www.ch-werner.de/sqliteodbc/>; connections use
   the driver name `SQLite3 ODBC Driver`.
3. Run `powerbi/set-path.ps1` once (right-click → *Run with PowerShell*). It writes the project folder into the
   `ProjectFolder` parameter; that change is local to your machine, so don't commit it.
4. Open `powerbi/<project>.pbip`, choose **Refresh** and accept the ODBC connection with *Default or Custom* credentials.

## Structure

```text
models/<core>/<project>/
├── data/<project>.sqlite          synthetic data, read by both versions
├── powerbi/
│   ├── <project>.pbip             open in Power BI Desktop (File → Save as converts it to .pbix)
│   ├── <project>.SemanticModel/   tables, relationships, measures and Power Query (TMDL)
│   ├── <project>.Report/          report pages and theme
│   ├── connection.pq              the Power Query (M) connection script
│   └── set-path.ps1               points the connection at this project folder
├── scripts/
│   ├── schema.sql                 the model as SQLite DDL, with its relationships
│   └── measures.dax               every DAX measure of the Power BI model
├── custom/
│   ├── server.py                  local server: page, filters and queries
│   ├── report.json                frame, pages, visuals, filters and the SQL behind each visual
│   └── index.html, app.js, styles.css
└── images/                        custom report screenshots
```

## Agro

<details>
<summary><strong>Resultado da Desmama</strong> · Operacional · Weaning results: herd size, calves sold at weaning, revenue against target, average weight and losses.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/agro/resultado_desmama/custom/) | `python models/agro/resultado_desmama/custom/server.py` |
| Power BI | [`powerbi/`](models/agro/resultado_desmama/powerbi/) | run `set-path.ps1`, then open `resultado_desmama.pbip` |

**Filters:** Ano, Raça, Sexo, Manejo

**Visão geral**

<img src="models/agro/resultado_desmama/images/1-visao-geral.png" alt="Resultado da Desmama: Visão geral" width="100%">

**Manejo**

<img src="models/agro/resultado_desmama/images/2-manejo.png" alt="Resultado da Desmama: Manejo" width="100%">

**Data model:** `calendario` (DAX) · `tb_rebanho` (960) · `tb_desmame` (912) · `tb_baixas` (48)

```mermaid
erDiagram
    tb_rebanho ||--o{ tb_desmame : "id_animal"
    tb_rebanho ||--o{ tb_baixas : "id_animal"
    calendario ||--o{ tb_desmame : "data_venda = data"
    calendario ||--o{ tb_baixas : "data"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_rebanho {
        int id_animal
        string brinco
        string raca
        string sexo
        string manejo
        date nascimento
        float valor_aquisicao
    }
    tb_desmame {
        int id_animal
        date previsao_desmame
        date data_venda
        float peso_venda
        float preco_kg
        float valor_venda
    }
    tb_baixas {
        int id_animal
        date data
        string causa
    }
```

**Measures:** `rebanho`, `desmamados`, `faturamento`, `meta_faturamento`, `peso_medio`, `preco_medio_kg`, `baixas`, `mortalidade`, `meta_desmame`, `atingimento_faturamento`, `meta_peso_venda`, `desmames_pendentes`, `dias_atraso`

</details>

<details>
<summary><strong>Cotações da Arroba</strong> · Operacional · Cattle price tracking: daily arroba indicator in BRL and USD, exchange rate and weekly regional prices by category.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/agro/cotacoes_arroba/custom/) | `python models/agro/cotacoes_arroba/custom/server.py` |
| Power BI | [`powerbi/`](models/agro/cotacoes_arroba/powerbi/) | run `set-path.ps1`, then open `cotacoes_arroba.pbip` |

**Filters:** Ano, Categoria

**Cotações**

<img src="models/agro/cotacoes_arroba/images/1-cotacoes.png" alt="Cotações da Arroba: Cotações" width="100%">

**Data model:** `calendario` (DAX) · `tb_indicador` (523) · `tb_cambio` (523) · `tb_regional` (420)

```mermaid
erDiagram
    calendario ||--o{ tb_indicador : "data"
    calendario ||--o{ tb_cambio : "data"
    calendario ||--o{ tb_regional : "data"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_indicador {
        date data
        float vlr_real
        float vlr_dolar
    }
    tb_cambio {
        date data
        float vlr_atual
    }
    tb_regional {
        date data
        string tipo
        float vlr_minimo
        float vlr_medio
        float vlr_maximo
    }
```

**Measures:** `arroba_atual`, `arroba_atual_usd`, `dolar_atual`, `arroba_media`, `dolar_medio`, `arroba_inicial`, `variacao_periodo`, `regional_minimo`, `regional_medio`, `regional_maximo`, `arroba_maxima`, `data_arroba_maxima`

</details>

<details>
<summary><strong>Inventário Bovino</strong> · Operacional · Herd inventory: head count and animal units by property, category, breed and ownership regime, with stocking rate.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/agro/inventario_bovino/custom/) | `python models/agro/inventario_bovino/custom/server.py` |
| Power BI | [`powerbi/`](models/agro/inventario_bovino/powerbi/) | run `set-path.ps1`, then open `inventario_bovino.pbip` |

**Filters:** Propriedade, Regime, Categoria

**Inventário**

<img src="models/agro/inventario_bovino/images/1-inventario.png" alt="Inventário Bovino: Inventário" width="100%">

**Data model:** `calendario` (DAX) · `tb_propriedades` (4) · `tb_bovinos` (2.600) · `tb_inventario_mensal` (96)

```mermaid
erDiagram
    tb_propriedades ||--o{ tb_bovinos : "propriedade"
    tb_propriedades ||--o{ tb_inventario_mensal : "propriedade"
    calendario ||--o{ tb_inventario_mensal : "data"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_propriedades {
        string propriedade
        float area_ha
    }
    tb_bovinos {
        int id_animal
        string propriedade
        string regime
        string categoria
        string raca
        string sexo
        float peso_kg
        float ua
    }
    tb_inventario_mensal {
        date data
        string propriedade
        int cabecas
        float ua
    }
```

**Measures:** `cabecas`, `ua_total`, `area_total`, `lotacao`, `pct_parceria`, `peso_medio`, `cabecas_mensal`, `lotacao_limite`, `participacao_maior_categoria`

</details>

<details>
<summary><strong>Resultado da Estação de Monta</strong> · Operacional · Breeding-season results: cows exposed, pregnancy rate by protocol and category, calvings and birth weight.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/agro/resultado_estacao/custom/) | `python models/agro/resultado_estacao/custom/server.py` |
| Power BI | [`powerbi/`](models/agro/resultado_estacao/powerbi/) | run `set-path.ps1`, then open `resultado_estacao.pbip` |

**Filters:** Estação, Raça, Categoria

**Estação**

<img src="models/agro/resultado_estacao/images/1-estacao.png" alt="Resultado da Estação de Monta: Estação" width="100%">

**Data model:** `calendario` (DAX) · `tb_estacoes` (2) · `tb_matrizes` (1.100) · `tb_estacao` (1.943) · `tb_partos` (1.371)

```mermaid
erDiagram
    tb_matrizes ||--o{ tb_estacao : "id_matriz"
    tb_matrizes ||--o{ tb_partos : "id_matriz"
    tb_estacoes ||--o{ tb_estacao : "estacao"
    tb_estacoes ||--o{ tb_partos : "estacao"
    calendario ||--o{ tb_partos : "data_parto = data"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_estacoes {
        string estacao
        date inicio
        date fim
    }
    tb_matrizes {
        int id_matriz
        string categoria
        string raca
        string lote
        float escore_corporal
    }
    tb_estacao {
        int id_matriz
        string estacao
        string protocolo
        date data_inicio
        date data_diagnostico
        string diagnostico
    }
    tb_partos {
        int id_matriz
        string estacao
        date data_parto
        string sexo_bezerro
        float peso_nascer
        string situacao
    }
```

**Measures:** `expostas`, `prenhes`, `taxa_prenhez`, `partos`, `nascidos_vivos`, `taxa_natalidade`, `peso_nascer`, `meta_taxa_prenhez`, `desvio_meta_prenhez`, `vazias`

</details>

## Departamento Pessoal

<details>
<summary><strong>Headcount</strong> · Painel · People analytics: headcount over time, hires and exits, turnover, salaries and workforce profile by unit.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/dp/headcount/custom/) | `python models/dp/headcount/custom/server.py` |
| Power BI | [`powerbi/`](models/dp/headcount/powerbi/) | run `set-path.ps1`, then open `headcount.pbip` |

**Filters:** Ano, Unidade, Centro de resultado

**Headcount**

<img src="models/dp/headcount/images/1-headcount.png" alt="Headcount: Headcount" width="100%">

**Quadro de pessoal**

<img src="models/dp/headcount/images/2-quadro-de-pessoal.png" alt="Headcount: Quadro de pessoal" width="100%">

**Data model:** `calendario` (DAX) · `tb_colaboradores` (720)

```mermaid
erDiagram
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_colaboradores {
        string matricula
        string unidade
        string centro_resultado
        string cargo_grupo
        string sexo
        date data_nascimento
        date data_admissao
        date data_desligamento
        string motivo_desligamento
        string vinculo
        string escolaridade
        float salario
        string pcd
        string faixa_etaria
        string faixa_tempo_casa
    }
```

**Measures:** `headcount`, `admissoes`, `desligamentos`, `turnover`, `folha_mensal`, `salario_medio`, `pct_feminino`, `pcd`, `headcount_12m`, `variacao_headcount`, `meta_turnover`, `saldo_vagas`

> Headcount is measured at the last date of the selected period; the calendar is not related to the employee table, so each measure reads the period dates itself.

</details>

## Obra

<details>
<summary><strong>Folha de Obra</strong> · Operacional · Construction-site payroll: weekly labour cost, overtime and site expenses by project, cost centre, role and payment type.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/obra/folha_de_obra/custom/) | `python models/obra/folha_de_obra/custom/server.py` |
| Power BI | [`powerbi/`](models/obra/folha_de_obra/powerbi/) | run `set-path.ps1`, then open `folha_de_obra.pbip` |

**Filters:** Ano, Projeto, Centro de custos, Pagamento

**Geral**

<img src="models/obra/folha_de_obra/images/1-geral.png" alt="Folha de Obra: Geral" width="100%">

**Detalhamento**

<img src="models/obra/folha_de_obra/images/2-detalhamento.png" alt="Folha de Obra: Detalhamento" width="100%">

**Data model:** `calendario` (DAX) · `tb_folha` (9.512)

```mermaid
erDiagram
    calendario ||--o{ tb_folha : "semana = data"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_folha {
        int id_lancamento
        date semana
        string periodo
        string projeto
        string centro_custos
        string cc_superior
        string funcao
        string tipo_pagamento
        string colaborador
        int dias_trabalhados
        float custo_diaria
        float total_diaria
        float hora_extra
        float alimentacao
        float combustivel
        float material
        float impostos
        float outros
        float total
    }
```

**Measures:** `total_geral`, `mao_de_obra`, `demais_custos`, `dias_trabalhados`, `custo_medio_dia`, `colaboradores`, `material`, `alimentacao`, `combustivel`, `impostos`, `hora_extra`, `pct_hora_extra`, `limite_hora_extra`, `pct_mao_de_obra`, `participacao_maior_funcao`

</details>

<details>
<summary><strong>Loteamento</strong> · Resultado · Land subdivision results: lots and common areas on the municipal subdivision layer, sales pace against target and stock, buyer profile, brokers, payment plans and receivables.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/obra/loteamento/custom/) | `python models/obra/loteamento/custom/server.py` |
| Power BI | [`powerbi/`](models/obra/loteamento/powerbi/) | run `set-path.ps1`, then open `loteamento.pbip` |

**Filters:** Situação, Quadra

**Loteamento**

<img src="models/obra/loteamento/images/1-loteamento.png" alt="Loteamento: Loteamento" width="100%">

**Comercialização**

<img src="models/obra/loteamento/images/2-comercializacao.png" alt="Loteamento: Comercialização" width="100%">

**Data model:** `calendario` (DAX) · `tb_lotes` (50) · `tb_areas` (6) · `tb_loteamentos` (286) · `tb_vendas` (26) · `tb_recebiveis` (1.656)

```mermaid
erDiagram
    calendario ||--o{ tb_lotes : "data_venda = data"
    tb_lotes ||--o{ tb_vendas : "lote"
    tb_lotes ||--o{ tb_recebiveis : "lote"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_lotes {
        string lote
        string quadra
        string zona
        float area_m2
        float frente_m
        float valor_m2
        float valor_total
        string status
        float latitude
        float longitude
        date data_venda
        string poligono
    }
    tb_areas {
        string nome
        string zona
        float area_m2
        float latitude
        float longitude
        string poligono
    }
    tb_loteamentos {
        string codigo
        string nome
        string situacao
        string fechamento
        string tipologia
        int ano_alvara
        int lotes_cadastro
        string poligono
    }
    tb_vendas {
        string lote
        date data_venda
        string tipo_pessoa
        string sexo
        string faixa_renda
        string setor_economico
        string cidade_comprador
        string imobiliaria
        string corretor
        string plano
        int parcelas
        float valor_ato
        float valor_parcela
    }
    tb_recebiveis {
        string lote
        int parcela
        date vencimento
        int ano
        float valor
        string situacao
    }
```

**Measures:** `lotes`, `vendidos`, `disponiveis`, `pct_vendido`, `vgv`, `vgv_vendido`, `area_total`, `area_media`, `valor_m2_medio`, `ticket_medio`, `vgv_disponivel`, `absorcao_acumulada`, `meta_absorcao`, `reservados`, `vgv_reservado`, `estoque`, `meta_absorcao_hoje`, `desvio_absorcao`, `ritmo_mensal`, `meses_para_vender`, `compradores`, `valor_ato`, `parcela_media`, `prazo_medio`, `vendas_financiadas`, `recebido`, `a_receber`, `em_atraso`, `recebiveis`, `inadimplencia`

> Lots are synthetic, laid out inside the registered boundary of subdivision 62 of the municipal subdivision layer (`tb_loteamentos`, the KML used as the map's reference layer), as many as its record lists.

> The sales chart follows the calendar (sale date), so it only counts sold lots; the map and table show every lot.

</details>

## Vendas

<details>
<summary><strong>Balanço Anual de Vendas</strong> · Painel · Annual sales balance: revenue against monthly store targets, profit and margin, top products and category mix.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/vendas/balanco_anual/custom/) | `python models/vendas/balanco_anual/custom/server.py` |
| Power BI | [`powerbi/`](models/vendas/balanco_anual/powerbi/) | run `set-path.ps1`, then open `balanco_anual.pbip` |

**Filters:** Ano, Loja, Categoria

**Visão geral**

<img src="models/vendas/balanco_anual/images/1-visao-geral.png" alt="Balanço Anual de Vendas: Visão geral" width="100%">

**Data model:** `calendario` (DAX) · `tb_produtos` (25) · `tb_lojas` (4) · `tb_vendas` (7.563) · `tb_metas` (96)

```mermaid
erDiagram
    tb_produtos ||--o{ tb_vendas : "id_produto"
    tb_lojas ||--o{ tb_vendas : "loja"
    calendario ||--o{ tb_vendas : "data"
    tb_lojas ||--o{ tb_metas : "loja"
    calendario ||--o{ tb_metas : "data"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_produtos {
        int id_produto
        string produto
        string categoria
        float preco_lista
    }
    tb_lojas {
        string loja
    }
    tb_vendas {
        int id_venda
        date data
        int id_produto
        string loja
        int quantidade
        float faturamento
        float custo
    }
    tb_metas {
        date data
        string loja
        float meta
    }
```

**Measures:** `faturamento`, `quantidade`, `custo`, `lucro`, `rentabilidade`, `meta`, `atingimento`, `ticket_medio`

> Targets are set per store and month, so the category filter changes revenue but not the target.

</details>

<details>
<summary><strong>Análise de Varejo</strong> · Painel · Retail analysis on a star schema: net sales, margin and year-over-year change by product, store and region, plus promotions.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/vendas/analise_varejo/custom/) | `python models/vendas/analise_varejo/custom/server.py` |
| Power BI | [`powerbi/`](models/vendas/analise_varejo/powerbi/) | run `set-path.ps1`, then open `analise_varejo.pbip` |

**Filters:** Ano, Categoria, Região, Tipo de loja

**Visão geral**

<img src="models/vendas/analise_varejo/images/1-visao-geral.png" alt="Análise de Varejo: Visão geral" width="100%">

**Promoções**

<img src="models/vendas/analise_varejo/images/2-promocoes.png" alt="Análise de Varejo: Promoções" width="100%">

**Data model:** `calendario` (DAX) · `d_produtos` (50) · `d_lojas` (12) · `d_promocoes` (7) · `f_vendas` (21.432)

```mermaid
erDiagram
    d_produtos ||--o{ f_vendas : "id_produto"
    d_lojas ||--o{ f_vendas : "id_loja"
    d_promocoes ||--o{ f_vendas : "id_promocao"
    calendario ||--o{ f_vendas : "data"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    d_produtos {
        int id_produto
        string produto
        string subcategoria
        string categoria
        string marca
        float preco_unitario
        float custo_unitario
    }
    d_lojas {
        int id_loja
        string loja
        string tipo_loja
        string cidade
        string estado
        string regiao
    }
    d_promocoes {
        int id_promocao
        string promocao
        string tipo
        float percentual_desconto
    }
    f_vendas {
        date data
        int id_produto
        int id_loja
        int id_promocao
        int quantidade
        float preco_unitario
        float custo_unitario
        float valor_bruto
        float desconto
        float valor_liquido
        float custo_total
    }
```

**Measures:** `vendas_brutas`, `descontos`, `vendas_liquidas`, `custo`, `margem`, `margem_pct`, `unidades`, `preco_medio`, `vendas_ano_anterior`, `vendas_ultimo_ano`, `vendas_ano_base`, `var_ano_anterior`, `pct_promocao`, `participacao_maior_regiao`, `margem_com_promocao`, `margem_sem_promocao`, `diferenca_margem_promocao`

</details>

## Shopping Center

<details>
<summary><strong>Resultado do Shopping</strong> · Resultado · Shopping center result: NOI against target, gross and net delinquency with the largest offenders, and utilities against target.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/shopping/resultado_shopping/custom/) | `python models/shopping/resultado_shopping/custom/server.py` |
| Power BI | [`powerbi/`](models/shopping/resultado_shopping/powerbi/) | run `set-path.ps1`, then open `resultado_shopping.pbip` |

**Filters:** Ano, Segmento

**Resultado**

<img src="models/shopping/resultado_shopping/images/1-resultado.png" alt="Resultado do Shopping: Resultado" width="100%">

**Data model:** `calendario` (DAX) · `tb_lojistas` (60) · `tb_resultado` (48) · `tb_cobranca` (1.440) · `tb_consumo` (96)

```mermaid
erDiagram
    calendario ||--o{ tb_resultado : "data"
    calendario ||--o{ tb_cobranca : "data"
    tb_lojistas ||--o{ tb_cobranca : "id_lojista"
    calendario ||--o{ tb_consumo : "data"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_lojistas {
        int id_lojista
        string lojista
        string segmento
        string luc
        float area_m2
        float risco
    }
    tb_resultado {
        date data
        string cenario
        float receita
        float despesa
    }
    tb_cobranca {
        date data
        int id_lojista
        float faturado
        float recebido
        float recuperado
    }
    tb_consumo {
        date data
        string utilidade
        string cenario
        float quantidade
        float custo
    }
```

**Measures:** `receita`, `despesa`, `noi`, `receita_meta`, `despesa_meta`, `noi_meta`, `margem_noi`, `atingimento_noi`, `noi_ano_anterior`, `faturado`, `em_aberto`, `em_aberto_liquido`, `inad_bruta`, `inad_liquida`, `meta_inad_liquida`, `energia`, `energia_meta`, `agua`, `agua_meta`, `energia_vs_meta`, `agua_vs_meta`

</details>

<details>
<summary><strong>Público do Wi-Fi</strong> · Painel · Wi-Fi audience: unique and new users, age, sex and device, catchment areas on a map with penetration, and visit times.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/shopping/publico_wifi/custom/) | `python models/shopping/publico_wifi/custom/server.py` |
| Power BI | [`powerbi/`](models/shopping/publico_wifi/powerbi/) | run `set-path.ps1`, then open `publico_wifi.pbip` |

**Filters:** Ano, Zona, Sexo, Aparelho

**Público**

<img src="models/shopping/publico_wifi/images/1-publico.png" alt="Público do Wi-Fi: Público" width="100%">

**Data model:** `calendario` (DAX) · `tb_areas` (10) · `tb_acessos` (47.038)

```mermaid
erDiagram
    tb_areas ||--o{ tb_acessos : "id_area"
    calendario ||--o{ tb_acessos : "data"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_areas {
        string id_area
        string area
        string cidade
        string zona
        int populacao
        float latitude
        float longitude
    }
    tb_acessos {
        int id_acesso
        date data
        int hora
        string usuario
        date data_cadastro
        string sexo
        string faixa_etaria
        string aparelho
        string id_area
    }
```

**Measures:** `acessos`, `usuarios`, `novos_usuarios`, `frequencia`, `populacao`, `penetracao`, `participacao_primaria`, `participacao_maior_faixa`

> Users are pseudonymous identifiers; no personal document is stored.

</details>

<details>
<summary><strong>Ordens de Serviço</strong> · Operacional · Work orders: volume and status, on-time completion by sector against target, late orders to act on, and authorised people.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/shopping/ordens_servico/custom/) | `python models/shopping/ordens_servico/custom/server.py` |
| Power BI | [`powerbi/`](models/shopping/ordens_servico/powerbi/) | run `set-path.ps1`, then open `ordens_servico.pbip` |

**Filters:** Ano, Setor, Status, Tipo de serviço

**Ordens de serviço**

<img src="models/shopping/ordens_servico/images/1-ordens-de-servico.png" alt="Ordens de Serviço: Ordens de serviço" width="100%">

**Pessoas autorizadas**

<img src="models/shopping/ordens_servico/images/2-pessoas-autorizadas.png" alt="Ordens de Serviço: Pessoas autorizadas" width="100%">

**Data model:** `calendario` (DAX) · `tb_os` (1.900) · `tb_os_autorizados` (4.780)

```mermaid
erDiagram
    calendario ||--o{ tb_os : "dt_cadastro = data"
    tb_os ||--o{ tb_os_autorizados : "id_os"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_os {
        string id_os
        string tipo
        string prestador
        string setor
        string lojista
        date dt_cadastro
        date dt_inicio
        date dt_prazo
        date dt_conclusao
        string status
    }
    tb_os_autorizados {
        string id_os
        string nome
        string documento
        string prestador
    }
```

**Measures:** `os`, `em_aberto`, `concluidas`, `no_prazo`, `meta_no_prazo`, `atrasadas`, `prazo_medio`, `dias_atraso`, `autorizados`, `duracao_prevista`, `participacao_maior_setor`

> People and documents are fictitious and masked; no real identification is stored.

</details>

## Corporativo

<details>
<summary><strong>Atendimentos</strong> · Painel · Customer service: clients served, cases, payment slips and balances against the previous month, human response time, resolution, ratings, contact reasons and AI interactions.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/corporativo/atendimentos/custom/) | `python models/corporativo/atendimentos/custom/server.py` |
| Power BI | [`powerbi/`](models/corporativo/atendimentos/powerbi/) | run `set-path.ps1`, then open `atendimentos.pbip` |

**Filters:** Ano, Assistente, Motivo do contato

**Atendimentos**

<img src="models/corporativo/atendimentos/images/1-atendimentos.png" alt="Atendimentos: Atendimentos" width="100%">

**Data model:** `calendario` (DAX) · `tb_atendimentos` (14.000) · `tb_contato_inicial` (14.000) · `tb_interacoes_ia` (28.113) · `tb_servicos` (11.926) · `tb_atendimento_humano` (2.572) · `tb_contato_final` (10.042) · `tb_avaliacoes` (4.514)

```mermaid
erDiagram
    tb_atendimentos ||--o{ tb_contato_inicial : "id"
    tb_atendimentos ||--o{ tb_interacoes_ia : "id"
    tb_atendimentos ||--o{ tb_servicos : "id"
    tb_atendimentos ||--o{ tb_atendimento_humano : "id"
    tb_atendimentos ||--o{ tb_contato_final : "id"
    tb_atendimentos ||--o{ tb_avaliacoes : "id"
    calendario ||--o{ tb_atendimentos : "data"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_atendimentos {
        int id
        string id_cliente
        string bot
        date data
        string novo_cliente
    }
    tb_contato_inicial {
        int id
        string motivo
        string menu
        date data
    }
    tb_interacoes_ia {
        int id
        string tag
        date data
    }
    tb_servicos {
        int id
        string servico
        date data
    }
    tb_atendimento_humano {
        int id
        string tipo
        float tempo_resposta_min
        date data_resposta
    }
    tb_contato_final {
        int id
        string resolvido
        date data
    }
    tb_avaliacoes {
        int id
        int nota
        string avaliacao
        date data
    }
```

**Measures:** `atendimentos`, `clientes_atendidos`, `novos_clientes`, `clientes_recorrentes`, `ocorrencias_registradas`, `boletos_emitidos`, `saldos_consultados`, `clientes_atendidos_mes_anterior`, `ocorrencias_mes_anterior`, `boletos_mes_anterior`, `saldos_mes_anterior`, `interacoes_ia`, `tempo_resposta_h`, `meta_tempo_resposta_h`, `resolvidos`, `respostas_finais`, `avaliacoes`, `nota_media`, `satisfeitos`, `participacao_maior_motivo`, `contatos`

> Each attendance is one conversation; the other tables hold its steps (first contact, AI interactions, services, transfer to a person, final answer and rating) and relate to it by `id`.

</details>

<details>
<summary><strong>Demonstrativo de Resultado</strong> · Resultado · Cash-basis income statement: revenue, expenses, gross and net result, the statement by cash group, cost centres and projects.</summary>

<br>

| Version | Folder | Open |
| --- | --- | --- |
| Custom | [`custom/`](models/corporativo/resultado_financeiro/custom/) | `python models/corporativo/resultado_financeiro/custom/server.py` |
| Power BI | [`powerbi/`](models/corporativo/resultado_financeiro/powerbi/) | run `set-path.ps1`, then open `resultado_financeiro.pbip` |

**Filters:** Ano, Empresa, Centro de custos, Tipo DRE

**Resultado**

<img src="models/corporativo/resultado_financeiro/images/1-resultado.png" alt="Demonstrativo de Resultado: Resultado" width="100%">

**Data model:** `calendario` (DAX) · `tb_caixa` (9.000)

```mermaid
erDiagram
    calendario ||--o{ tb_caixa : "dt_pagamento = data"
    calendario {
        date data
        int ano
        int mes_num
        string mes
        int ano_mes_num
        string mes_ano
    }
    tb_caixa {
        int lancamento
        string empresa
        string filial
        string centro_custo
        string projeto
        string grupo_caixa
        string subgrupo
        string dre_tipo
        string variacao
        string contraparte
        date dt_vencimento
        date dt_pagamento
        float valor
    }
```

**Measures:** `receita`, `despesa`, `resultado_bruto`, `resultado_liquido`, `mutuos_aportes`, `margem_bruta`, `margem_liquida`, `peso_despesa`, `valor`, `pct_receita`

</details>

---

© 2026 Power BI Templates · Todos os direitos reservados
