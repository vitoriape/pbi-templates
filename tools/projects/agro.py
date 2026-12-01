"""Agro business core: weaning results, cattle prices, herd inventory and breeding season."""
from __future__ import annotations

from datetime import date, timedelta

from templating import html
from templating.model import Col, Html, Measure, Page, Project, Slicer, Table

from .common import END, MONTH_KEY, MONTH_LABEL, YEAR, calendar, days, money, random_date, rng, weighted

BREEDS = {"Nelore": 50, "Angus": 15, "Senepol": 10, "Mestiço": 25}


def resultado_desmama() -> Project:
    r = rng("resultado_desmama")
    herd, weaning, losses = [], [], []
    for animal in range(1, 961):
        born = random_date(r, date(2023, 6, 1), date(2025, 4, 30))
        sex = r.choice(["Macho", "Fêmea"])
        handling = weighted(r, {"Pasto": 55, "Semiconfinamento": 30, "Confinamento": 15})
        herd.append((animal, f"BR-{animal:04d}", weighted(r, BREEDS), sex, handling, born, money(r.uniform(1700, 2600))))
        if r.random() < 0.05:
            losses.append((animal, min(born + timedelta(days=r.randint(5, 200)), END),
                           weighted(r, {"Doença": 45, "Acidente": 20, "Predador": 15, "Desconhecida": 20})))
            continue
        forecast = born + timedelta(days=210)
        sold = forecast + timedelta(days=r.randint(0, 45))
        weight = r.gauss(235 if sex == "Macho" else 210, 18) + {"Pasto": 0, "Semiconfinamento": 12, "Confinamento": 22}[handling]
        price = r.uniform(13.5, 17.5)
        if sold <= END:
            weaning.append((animal, forecast, sold, round(weight, 1), round(price, 2), money(weight * price)))
        else:
            weaning.append((animal, forecast, None, None, None, None))
    tables = [
        calendar(),
        Table("tb_rebanho", [Col("id_animal", "int", key=True), Col("brinco"), Col("raca"), Col("sexo"), Col("manejo"),
                             Col("nascimento", "date"), Col("valor_aquisicao", "money")], herd),
        Table("tb_desmame", [Col("id_animal", "int", key=True), Col("previsao_desmame", "date"), Col("data_venda", "date"),
                             Col("peso_venda", "num", fmt="#,0.0"), Col("preco_kg", "money"), Col("valor_venda", "money")], weaning),
        Table("tb_baixas", [Col("id_animal", "int", key=True), Col("data", "date"), Col("causa")], losses),
    ]
    m = [
        Measure("rebanho", "COUNTROWS('tb_rebanho')", "#,0"),
        Measure("desmamados", "CALCULATE(COUNTROWS('tb_desmame'), NOT ISBLANK('tb_desmame'[data_venda]))", "#,0"),
        Measure("faturamento", "SUM('tb_desmame'[valor_venda])", "R$ #,0"),
        Measure("meta_faturamento", "[rebanho] * 3500", "R$ #,0"),
        Measure("peso_medio", "AVERAGE('tb_desmame'[peso_venda])", "#,0.0 kg"),
        Measure("preco_medio_kg", "DIVIDE([faturamento], SUM('tb_desmame'[peso_venda]))", "R$ #,0.00"),
        Measure("baixas", "COUNTROWS('tb_baixas')", "#,0"),
        Measure("mortalidade", "DIVIDE([baixas], [rebanho])", "0.0%"),
        Measure("meta_desmame", "[rebanho] * 0.85", "#,0"),
    ]
    m += [
        Measure("html_header", html.header("Resultado da Desmama", "Rebanho, vendas de bezerros e perdas",
                                           "MAX('tb_desmame'[data_venda])"), folder="HTML"),
        Measure("html_kpis", html.kpis([
            ("Rebanho", "[rebanho]", "#,0", '"animais cadastrados"'),
            ("Desmamados", "[desmamados]", "#,0", '"vendidos na desmama"'),
            ("Faturamento", "[faturamento]", "R$ #,0", '"preço médio " & FORMAT([preco_medio_kg], "R$ #,0.00") & "/kg"'),
            ("Peso médio", "[peso_medio]", "#,0.0 kg", '"na venda"'),
            ("Mortalidade", "[mortalidade]", "0.0%", 'FORMAT([baixas], "#,0") & " baixas"'),
        ]), folder="HTML"),
        Measure("html_faturamento_mensal", html.timeseries("Faturamento mensal", MONTH_KEY, MONTH_LABEL,
                                                          [("Faturamento", "[faturamento]", "#2563eb", "bar")], "R$ #,0"), folder="HTML"),
        Measure("html_metas", html.progress("Metas", [
            ("Faturamento", "[faturamento]", "[meta_faturamento]", "R$ #,0"),
            ("Animais desmamados (85% do rebanho)", "[desmamados]", "[meta_desmame]", "#,0"),
        ]), folder="HTML"),
        Measure("html_raca", html.donut("Rebanho por raça", "'tb_rebanho'[raca]", "[rebanho]", "#,0", "animais"), folder="HTML"),
        Measure("html_baixas", html.bars("Baixas por causa", "'tb_baixas'[causa]", "[baixas]", "#,0", tone="#dc2626"), folder="HTML"),
        Measure("html_peso_manejo", html.bars("Peso médio por manejo", "'tb_rebanho'[manejo]", "[peso_medio]", "#,0.0 kg",
                                              tone="#16a34a"), folder="HTML"),
    ]
    return Project(
        "agro", "resultado_desmama", "Resultado da Desmama",
        "Weaning results: herd size, calves sold at weaning, revenue against target, average weight and losses.",
        tables,
        [("tb_desmame.id_animal", "tb_rebanho.id_animal"), ("tb_baixas.id_animal", "tb_rebanho.id_animal"),
         ("tb_desmame.data_venda", "calendario.data"), ("tb_baixas.data", "calendario.data")],
        m,
        [Page("Visão geral", "html_header", "html_kpis",
              [Html("html_faturamento_mensal"), Html("html_metas"), Html("html_raca"), Html("html_baixas")],
              [YEAR, Slicer("tb_rebanho", "raca", "Raça"), Slicer("tb_rebanho", "sexo", "Sexo")]),
         Page("Manejo", "html_header", "html_kpis", [Html("html_peso_manejo"), Html("html_raca")],
              [YEAR, Slicer("tb_rebanho", "manejo", "Manejo")])],
    )


def cotacoes_arroba() -> Project:
    r = rng("cotacoes_arroba")
    arroba, dollar, indicator, regional = 225.0, 4.95, [], []
    exchange = []
    for d in days():
        if d.weekday() >= 5:
            continue
        arroba = max(180.0, arroba * (1 + r.gauss(0.0003, 0.008)))
        dollar = max(4.5, dollar * (1 + r.gauss(0.0002, 0.006)))
        exchange.append((d, round(dollar, 4)))
        indicator.append((d, round(arroba, 2), round(arroba / dollar, 2)))
        if d.weekday() == 0:
            for kind, factor in (("Boi gordo", 1.0), ("Vaca gorda", 0.92), ("Novilha", 0.96), ("Bezerro", 1.12)):
                mid = arroba * factor * r.uniform(0.97, 1.03)
                regional.append((d, kind, round(mid * r.uniform(0.9, 0.96), 2), round(mid, 2), round(mid * r.uniform(1.04, 1.1), 2)))
    tables = [
        calendar(),
        Table("tb_indicador", [Col("data", "date"), Col("vlr_real", "money"), Col("vlr_dolar", "num", fmt="US$ #,0.00")], indicator),
        Table("tb_cambio", [Col("data", "date"), Col("vlr_atual", "num", fmt="R$ #,0.0000")], exchange),
        Table("tb_regional", [Col("data", "date"), Col("tipo"), Col("vlr_minimo", "money"), Col("vlr_medio", "money"),
                              Col("vlr_maximo", "money")], regional),
    ]
    last = lambda table, column: (  # noqa: E731
        f"VAR _d = MAX('{table}'[data])\nRETURN CALCULATE(AVERAGE('{table}'[{column}]), '{table}'[data] = _d)")
    m = [
        Measure("arroba_atual", last("tb_indicador", "vlr_real"), "R$ #,0.00"),
        Measure("arroba_atual_usd", last("tb_indicador", "vlr_dolar"), "US$ #,0.00"),
        Measure("dolar_atual", last("tb_cambio", "vlr_atual"), "R$ #,0.0000"),
        Measure("arroba_media", "AVERAGE('tb_indicador'[vlr_real])", "R$ #,0.00"),
        Measure("arroba_media_usd", "AVERAGE('tb_indicador'[vlr_dolar])", "US$ #,0.00"),
        Measure("dolar_medio", "AVERAGE('tb_cambio'[vlr_atual])", "R$ #,0.0000"),
        Measure("arroba_inicial", "VAR _d = MIN('tb_indicador'[data])\nRETURN CALCULATE(AVERAGE('tb_indicador'[vlr_real]), 'tb_indicador'[data] = _d)",
                "R$ #,0.00"),
        Measure("variacao_periodo", "DIVIDE([arroba_atual] - [arroba_inicial], [arroba_inicial])", "+0.0%;-0.0%;0.0%"),
        Measure("regional_minimo", "AVERAGE('tb_regional'[vlr_minimo])", "R$ #,0.00"),
        Measure("regional_medio", "AVERAGE('tb_regional'[vlr_medio])", "R$ #,0.00"),
        Measure("regional_maximo", "AVERAGE('tb_regional'[vlr_maximo])", "R$ #,0.00"),
    ]
    m += [
        Measure("html_header", html.header("Cotações da Arroba", "Indicador do boi gordo, câmbio e preços regionais",
                                           "MAX('tb_indicador'[data])"), folder="HTML"),
        Measure("html_kpis", html.kpis([
            ("Arroba hoje", "[arroba_atual]", "R$ #,0.00", '"R$ por @"'),
            ("Arroba em dólar", "[arroba_atual_usd]", "US$ #,0.00", '"US$ por @"'),
            ("Dólar", "[dolar_atual]", "R$ #,0.0000", '"PTAX de referência"'),
            ("Variação no período", "[variacao_periodo]", "+0.0%;-0.0%;0.0%", '"desde " & FORMAT([arroba_inicial], "R$ #,0.00")'),
            ("Média do período", "[arroba_media]", "R$ #,0.00", '"R$ por @"'),
        ]), folder="HTML"),
        Measure("html_arroba", html.timeseries("Arroba do boi gordo · média mensal (R$/@)", MONTH_KEY, MONTH_LABEL,
                                               [("R$/@", "[arroba_media]", "#2563eb", "line")], "R$ #,0"), folder="HTML"),
        Measure("html_dolar", html.timeseries("Dólar · média mensal (R$)", MONTH_KEY, MONTH_LABEL,
                                              [("R$/US$", "[dolar_medio]", "#16a34a", "line")], "R$ #,0.00"), folder="HTML"),
        Measure("html_tipos", html.bars("Preço médio por categoria (R$/@)", "'tb_regional'[tipo]", "[regional_medio]",
                                        "R$ #,0.00", tone="#f59e0b"), folder="HTML"),
        Measure("html_faixas", html.table("Faixa de preços por categoria", [("'tb_regional'[tipo]", "Categoria")], [
            ("Médio", "[regional_medio]", "R$ #,0.00"), ("Mínimo", "[regional_minimo]", "R$ #,0.00"),
            ("Máximo", "[regional_maximo]", "R$ #,0.00")]), folder="HTML"),
    ]
    return Project(
        "agro", "cotacoes_arroba", "Cotações da Arroba",
        "Cattle price tracking: daily arroba indicator in BRL and USD, exchange rate and weekly regional prices by category.",
        tables,
        [("tb_indicador.data", "calendario.data"), ("tb_cambio.data", "calendario.data"), ("tb_regional.data", "calendario.data")],
        m,
        [Page("Cotações", "html_header", "html_kpis",
              [Html("html_arroba"), Html("html_dolar"), Html("html_tipos"), Html("html_faixas")],
              [YEAR, Slicer("tb_regional", "tipo", "Categoria")])],
    )


def inventario_bovino() -> Project:
    r = rng("inventario_bovino")
    properties = [("Propriedade Norte", 1850.0), ("Propriedade Sul", 1320.0), ("Propriedade Leste", 960.0), ("Retiro Oeste", 640.0)]
    categories = {"Vaca": (32, 480), "Novilha": (18, 330), "Bezerro(a)": (22, 170), "Garrote": (12, 300), "Boi": (14, 520),
                  "Touro": (2, 780)}
    animals = []
    for animal in range(1, 2601):
        category = weighted(r, {k: v[0] for k, v in categories.items()})
        place = weighted(r, {p: area for p, area in properties})
        sex = "Fêmea" if category in ("Vaca", "Novilha") else "Macho" if category in ("Boi", "Touro", "Garrote") else r.choice(["Macho", "Fêmea"])
        weight = max(80.0, r.gauss(categories[category][1], categories[category][1] * 0.1))
        animals.append((animal, place, weighted(r, {"Própria": 70, "Parceria": 30}), category, weighted(r, BREEDS), sex,
                        round(weight, 1), round(weight / 450, 3)))
    monthly = []
    for place, area in properties:
        heads = sum(1 for a in animals if a[1] == place) * r.uniform(0.82, 0.9)
        for year in (2024, 2025):
            for month in range(1, 13):
                heads *= 1 + r.gauss(0.006, 0.02)
                monthly.append((date(year, month, 1), place, int(heads), round(heads * 0.82, 1)))
    tables = [
        calendar(),
        Table("tb_propriedades", [Col("propriedade"), Col("area_ha", "num", fmt="#,0.0 ha")], properties),
        Table("tb_bovinos", [Col("id_animal", "int", key=True), Col("propriedade"), Col("regime"), Col("categoria"), Col("raca"),
                             Col("sexo"), Col("peso_kg", "num", fmt="#,0.0"), Col("ua", "num", fmt="#,0.00")], animals),
        Table("tb_inventario_mensal", [Col("data", "date"), Col("propriedade"), Col("cabecas", "int"), Col("ua", "num", fmt="#,0.0")],
              monthly),
    ]
    m = [
        Measure("cabecas", "COUNTROWS('tb_bovinos')", "#,0"),
        Measure("ua_total", "SUM('tb_bovinos'[ua])", "#,0.0"),
        Measure("area_total", "SUM('tb_propriedades'[area_ha])", "#,0 ha"),
        Measure("lotacao", "DIVIDE([ua_total], [area_total])", "#,0.00 UA/ha"),
        Measure("pct_parceria", "DIVIDE(CALCULATE([cabecas], 'tb_bovinos'[regime] = \"Parceria\"), [cabecas])", "0.0%"),
        Measure("peso_medio", "AVERAGE('tb_bovinos'[peso_kg])", "#,0.0 kg"),
        Measure("cabecas_mensal", "SUM('tb_inventario_mensal'[cabecas])", "#,0"),
    ]
    m += [
        Measure("html_header", html.header("Inventário Bovino", "Rebanho por propriedade, categoria e raça",
                                           "MAX('tb_inventario_mensal'[data])"), folder="HTML"),
        Measure("html_kpis", html.kpis([
            ("Cabeças", "[cabecas]", "#,0", '"animais no inventário"'),
            ("Unidades animais", "[ua_total]", "#,0.0", '"1 UA = 450 kg"'),
            ("Lotação", "[lotacao]", "#,0.00", 'FORMAT([area_total], "#,0") & " ha de pasto"'),
            ("Em parceria", "[pct_parceria]", "0.0%", '"do rebanho"'),
            ("Peso médio", "[peso_medio]", "#,0.0 kg", '"por animal"'),
        ]), folder="HTML"),
        Measure("html_categoria", html.bars("Cabeças por categoria", "'tb_bovinos'[categoria]", "[cabecas]", "#,0"), folder="HTML"),
        Measure("html_raca", html.donut("Rebanho por raça", "'tb_bovinos'[raca]", "[cabecas]", "#,0", "cabeças"), folder="HTML"),
        Measure("html_propriedades", html.table("Lotação por propriedade", [("'tb_propriedades'[propriedade]", "Propriedade")], [
            ("Cabeças", "[cabecas]", "#,0"), ("UA", "[ua_total]", "#,0.0"), ("Área (ha)", "[area_total]", "#,0"),
            ("UA/ha", "[lotacao]", "#,0.00")]), folder="HTML"),
        Measure("html_evolucao", html.timeseries("Evolução do inventário (cabeças)", MONTH_KEY, MONTH_LABEL,
                                                 [("Cabeças", "[cabecas_mensal]", "#7c3aed", "line")], "#,0"), folder="HTML"),
    ]
    return Project(
        "agro", "inventario_bovino", "Inventário Bovino",
        "Herd inventory: head count and animal units by property, category, breed and ownership regime, with stocking rate.",
        tables,
        [("tb_bovinos.propriedade", "tb_propriedades.propriedade"),
         ("tb_inventario_mensal.propriedade", "tb_propriedades.propriedade"), ("tb_inventario_mensal.data", "calendario.data")],
        m,
        [Page("Inventário", "html_header", "html_kpis",
              [Html("html_categoria"), Html("html_raca"), Html("html_propriedades"), Html("html_evolucao")],
              [Slicer("tb_propriedades", "propriedade", "Propriedade"), Slicer("tb_bovinos", "regime", "Regime")])],
    )


def resultado_estacao() -> Project:
    r = rng("resultado_estacao")
    seasons = [("2023/2024", date(2023, 11, 1), date(2024, 2, 28)), ("2024/2025", date(2024, 11, 1), date(2025, 2, 28))]
    cows = []
    for cow in range(1, 1101):
        cows.append((cow, weighted(r, {"Novilha": 25, "Primípara": 20, "Multípara": 55}), weighted(r, BREEDS),
                     f"Lote {r.randint(1, 6)}", round(r.uniform(2.5, 4.0), 1)))
    exposures, births = [], []
    base_rate = {"IATF": 0.58, "IATF + Repasse": 0.86, "Monta natural": 0.74}
    category_bonus = {"Novilha": -0.06, "Primípara": -0.09, "Multípara": 0.03}
    for season, start, end in seasons:
        for cow, category, _, _, score in cows:
            if r.random() < 0.12:
                continue
            protocol = weighted(r, {"IATF": 35, "IATF + Repasse": 45, "Monta natural": 20})
            chance = base_rate[protocol] + category_bonus[category] + (score - 3.0) * 0.08
            pregnant = r.random() < chance
            diagnosis_day = start + timedelta(days=r.randint(30, 60))
            exposures.append((cow, season, protocol, start, diagnosis_day, "Prenhe" if pregnant else "Vazia"))
            if pregnant and r.random() < 0.95:
                birth = start + timedelta(days=285 + r.randint(0, (end - start).days))
                if birth <= END:
                    sex = r.choice(["Macho", "Fêmea"])
                    alive = "Vivo" if r.random() < 0.96 else "Natimorto"
                    births.append((cow, season, birth, sex, round(r.gauss(33 if sex == "Macho" else 31, 3), 1), alive))
    tables = [
        calendar(date(2023, 11, 1)),
        Table("tb_estacoes", [Col("estacao"), Col("inicio", "date"), Col("fim", "date")], seasons),
        Table("tb_matrizes", [Col("id_matriz", "int", key=True), Col("categoria"), Col("raca"), Col("lote"),
                              Col("escore_corporal", "num", fmt="0.0")], cows),
        Table("tb_estacao", [Col("id_matriz", "int", key=True), Col("estacao"), Col("protocolo"), Col("data_inicio", "date"),
                             Col("data_diagnostico", "date"), Col("diagnostico")], exposures),
        Table("tb_partos", [Col("id_matriz", "int", key=True), Col("estacao"), Col("data_parto", "date"), Col("sexo_bezerro"),
                            Col("peso_nascer", "num", fmt="#,0.0"), Col("situacao")], births),
    ]
    m = [
        Measure("expostas", "COUNTROWS('tb_estacao')", "#,0"),
        Measure("prenhes", "CALCULATE(COUNTROWS('tb_estacao'), 'tb_estacao'[diagnostico] = \"Prenhe\")", "#,0"),
        Measure("taxa_prenhez", "DIVIDE([prenhes], [expostas])", "0.0%"),
        Measure("partos", "COUNTROWS('tb_partos')", "#,0"),
        Measure("nascidos_vivos", "CALCULATE(COUNTROWS('tb_partos'), 'tb_partos'[situacao] = \"Vivo\")", "#,0"),
        Measure("taxa_natalidade", "DIVIDE([nascidos_vivos], [expostas])", "0.0%"),
        Measure("peso_nascer", "AVERAGE('tb_partos'[peso_nascer])", "#,0.0 kg"),
        Measure("meta_prenhez", "[expostas] * 0.8", "#,0"),
    ]
    m += [
        Measure("html_header", html.header("Resultado da Estação de Monta", "Prenhez, partos e desempenho por protocolo",
                                           "MAX('tb_partos'[data_parto])"), folder="HTML"),
        Measure("html_kpis", html.kpis([
            ("Matrizes expostas", "[expostas]", "#,0", '"na estação"'),
            ("Prenhes", "[prenhes]", "#,0", '"diagnóstico positivo"'),
            ("Taxa de prenhez", "[taxa_prenhez]", "0.0%", '"meta 80%"'),
            ("Partos", "[partos]", "#,0", 'FORMAT([taxa_natalidade], "0.0%") & " de natalidade"'),
            ("Peso ao nascer", "[peso_nascer]", "#,0.0 kg", '"média dos bezerros"'),
        ]), folder="HTML"),
        Measure("html_protocolo", html.bars("Taxa de prenhez por protocolo", "'tb_estacao'[protocolo]", "[taxa_prenhez]", "0.0%"),
                folder="HTML"),
        Measure("html_categoria", html.bars("Taxa de prenhez por categoria", "'tb_matrizes'[categoria]", "[taxa_prenhez]", "0.0%",
                                            tone="#16a34a"), folder="HTML"),
        Measure("html_partos", html.timeseries("Partos por mês", MONTH_KEY, MONTH_LABEL,
                                               [("Partos", "[partos]", "#db2777", "bar")], "#,0"), folder="HTML"),
        Measure("html_lotes", html.table("Resultado por lote", [("'tb_matrizes'[lote]", "Lote")], [
            ("Prenhez", "[taxa_prenhez]", "0.0%"), ("Expostas", "[expostas]", "#,0"), ("Prenhes", "[prenhes]", "#,0"),
            ("Partos", "[partos]", "#,0")]), folder="HTML"),
    ]
    return Project(
        "agro", "resultado_estacao", "Resultado da Estação de Monta",
        "Breeding-season results: cows exposed, pregnancy rate by protocol and category, calvings and birth weight.",
        tables,
        [("tb_estacao.id_matriz", "tb_matrizes.id_matriz"), ("tb_partos.id_matriz", "tb_matrizes.id_matriz"),
         ("tb_estacao.estacao", "tb_estacoes.estacao"), ("tb_partos.estacao", "tb_estacoes.estacao"),
         ("tb_partos.data_parto", "calendario.data")],
        m,
        [Page("Estação", "html_header", "html_kpis",
              [Html("html_protocolo"), Html("html_categoria"), Html("html_partos"), Html("html_lotes")],
              [Slicer("tb_estacoes", "estacao", "Estação"), Slicer("tb_matrizes", "raca", "Raça")])],
    )
