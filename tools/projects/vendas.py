"""Vendas business core: annual sales balance and retail analysis."""
from __future__ import annotations

from datetime import date

from templating import html
from templating.model import Col, Html, Measure, Page, Project, Slicer, Table

from .common import MONTH_KEY, MONTH_LABEL, YEAR, calendar, days, money, rng, weighted

CATALOGUE = {
    "Eletrônicos": [("Fone sem fio", 189), ("Caixa de som portátil", 249), ("Carregador rápido", 89), ("Smartwatch", 699),
                    ("Teclado mecânico", 329)],
    "Casa": [("Jogo de panelas", 459), ("Cafeteira", 299), ("Luminária de mesa", 139), ("Organizador", 59), ("Jogo de toalhas", 119)],
    "Esporte": [("Tênis de corrida", 399), ("Garrafa térmica", 99), ("Tapete de yoga", 129), ("Mochila esportiva", 219),
                ("Bicicleta ergométrica", 1490)],
    "Moda": [("Jaqueta corta-vento", 279), ("Camiseta básica", 59), ("Calça jeans", 189), ("Boné", 69), ("Óculos de sol", 159)],
    "Beleza": [("Kit skincare", 149), ("Perfume", 289), ("Secador de cabelo", 239), ("Protetor solar", 69), ("Escova alisadora", 199)],
}
SEASON = [0.85, 0.82, 0.92, 0.95, 1.05, 0.98, 0.97, 1.0, 0.96, 1.02, 1.25, 1.45]


def balanco_anual() -> Project:
    r = rng("balanco_anual")
    products = [(i, name, category, price) for i, (category, name, price) in
                enumerate(((c, n, p) for c, items in CATALOGUE.items() for n, p in items), start=1)]
    stores = {"Loja Centro": 1.3, "Loja Shopping": 1.6, "Loja Bairro": 0.8, "Loja Online": 1.1}
    sales, sale_id = [], 0
    for d in days():
        for store, weight in stores.items():
            for _ in range(r.randint(2, 5)):
                if r.random() > SEASON[d.month - 1] * weight / 1.6:
                    continue
                pid, _, _, price = r.choice(products)
                sale_id += 1
                qty = r.randint(1, 4)
                revenue = price * qty * r.uniform(0.9, 1.0) * (1.06 if d.year == 2025 else 1)
                sales.append((sale_id, d, pid, store, qty, money(revenue), money(revenue * r.uniform(0.52, 0.7))))
    targets = []
    for year in (2024, 2025):
        for month in range(1, 13):
            for store in stores:
                actual = sum(s[5] for s in sales if s[3] == store and s[1].year == year and s[1].month == month)
                targets.append((date(year, month, 1), store, money(round(actual * r.uniform(0.9, 1.12), -2))))
    tables = [
        calendar(),
        Table("tb_produtos", [Col("id_produto", "int", key=True), Col("produto"), Col("categoria"), Col("preco_lista", "money")],
              products),
        Table("tb_lojas", [Col("loja")], [(s,) for s in stores]),
        Table("tb_vendas", [Col("id_venda", "int", key=True), Col("data", "date"), Col("id_produto", "int", key=True), Col("loja"),
                            Col("quantidade", "int"), Col("faturamento", "money"), Col("custo", "money")], sales),
        Table("tb_metas", [Col("data", "date"), Col("loja"), Col("meta", "money")], targets),
    ]
    m = [
        Measure("faturamento", "SUM('tb_vendas'[faturamento])", "R$ #,0"),
        Measure("quantidade", "SUM('tb_vendas'[quantidade])", "#,0"),
        Measure("custo", "SUM('tb_vendas'[custo])", "R$ #,0"),
        Measure("lucro", "[faturamento] - [custo]", "R$ #,0"),
        Measure("rentabilidade", "DIVIDE([lucro], [faturamento])", "0.0%"),
        Measure("meta", "SUM('tb_metas'[meta])", "R$ #,0"),
        Measure("atingimento", "DIVIDE([faturamento], [meta])", "0.0%"),
        Measure("ticket_medio", "DIVIDE([faturamento], COUNTROWS('tb_vendas'))", "R$ #,0.00"),
    ]
    m += [
        Measure("html_header", html.header("Balanço Anual de Vendas", "Faturamento, metas e rentabilidade por loja e produto",
                                           "MAX('tb_vendas'[data])"), folder="HTML"),
        Measure("html_kpis", html.kpis([
            ("Faturamento", "[faturamento]", "R$ #,0", 'FORMAT([quantidade], "#,0") & " itens vendidos"'),
            ("Meta", "[meta]", "R$ #,0", '"soma das metas das lojas"'),
            ("Atingimento", "[atingimento]", "0.0%", '"faturamento / meta"'),
            ("Lucro", "[lucro]", "R$ #,0", '"faturamento - custo"'),
            ("Rentabilidade", "[rentabilidade]", "0.0%", '"ticket médio " & FORMAT([ticket_medio], "R$ #,0")'),
        ]), folder="HTML"),
        Measure("html_mensal", html.timeseries("Faturamento x meta", MONTH_KEY, MONTH_LABEL,
                                               [("Faturamento", "[faturamento]", "#2563eb", "bar"), ("Meta", "[meta]", "#f59e0b", "line")],
                                               "R$ #,0"), folder="HTML"),
        Measure("html_produtos", html.bars("Top 10 produtos", "'tb_produtos'[produto]", "[faturamento]", "R$ #,0", top=10), folder="HTML"),
        Measure("html_categorias", html.donut("Faturamento por categoria", "'tb_produtos'[categoria]", "[faturamento]", "R$ #,0",
                                              "faturamento"), folder="HTML"),
        Measure("html_lojas", html.bars("Atingimento da meta por loja", "'tb_lojas'[loja]", "[atingimento]", "0.0%", tone="#16a34a"),
                folder="HTML"),
    ]
    return Project(
        "vendas", "balanco_anual", "Balanço Anual de Vendas",
        "Annual sales balance: revenue against monthly store targets, profit and margin, top products and category mix.",
        tables,
        [("tb_vendas.id_produto", "tb_produtos.id_produto"), ("tb_vendas.loja", "tb_lojas.loja"), ("tb_vendas.data", "calendario.data"),
         ("tb_metas.loja", "tb_lojas.loja"), ("tb_metas.data", "calendario.data")],
        m,
        [Page("Visão geral", "html_header", "html_kpis",
              [Html("html_mensal"), Html("html_produtos"), Html("html_categorias"), Html("html_lojas")],
              [YEAR, Slicer("tb_lojas", "loja", "Loja"), Slicer("tb_produtos", "categoria", "Categoria")])],
        notes=["Targets are set per store and month, so the category slicer filters revenue but not the target."],
    )


def analise_varejo() -> Project:
    r = rng("analise_varejo")
    subcategories = {"Eletrônicos": ["Áudio", "Acessórios", "Wearables"], "Casa": ["Cozinha", "Decoração"],
                     "Esporte": ["Fitness", "Outdoor"], "Moda": ["Vestuário", "Acessórios de moda"], "Beleza": ["Cuidados", "Fragrâncias"]}
    products, pid = [], 0
    for category, items in CATALOGUE.items():
        for name, price in items:
            for variant in ("", " Plus"):
                pid += 1
                products.append((pid, name + variant, r.choice(subcategories[category]), category, f"Marca {'ABCDEF'[pid % 6]}",
                                 money(price * (1.35 if variant else 1)), money(price * (1.35 if variant else 1) * r.uniform(0.5, 0.66))))
    cities = [("São Paulo", "SP", "Sudeste"), ("Rio de Janeiro", "RJ", "Sudeste"), ("Belo Horizonte", "MG", "Sudeste"),
              ("Curitiba", "PR", "Sul"), ("Porto Alegre", "RS", "Sul"), ("Salvador", "BA", "Nordeste"), ("Recife", "PE", "Nordeste"),
              ("Fortaleza", "CE", "Nordeste"), ("Goiânia", "GO", "Centro-Oeste"), ("Brasília", "DF", "Centro-Oeste"),
              ("Manaus", "AM", "Norte"), ("Belém", "PA", "Norte")]
    stores = []
    for i, (city, state, region) in enumerate(cities, start=1):
        stores.append((i, f"Loja {i:02d} · {city}", weighted(r, {"Loja física": 60, "Quiosque": 20, "Online": 20}), city, state, region))
    promotions = [(1, "Sem promoção", "Sem promoção", 0.0), (2, "Volta às aulas", "Desconto sazonal", 0.1),
                  (3, "Dia das mães", "Desconto sazonal", 0.15), (4, "Liquidação de inverno", "Liquidação", 0.25),
                  (5, "Black Friday", "Liquidação", 0.3), (6, "Leve 3 pague 2", "Volume", 0.2), (7, "Natal", "Desconto sazonal", 0.12)]
    promo_months = {2: 2, 5: 3, 7: 4, 11: 5, 12: 7}
    sales = []
    for d in days():
        for _ in range(int(r.randint(22, 34) * SEASON[d.month - 1] * (1.08 if d.year == 2025 else 1))):
            product = r.choice(products)
            store = r.choice(stores)
            promo = promo_months.get(d.month, 1) if r.random() < 0.45 else (6 if r.random() < 0.06 else 1)
            qty = r.randint(1, 3) + (2 if promo == 6 else 0)
            gross = product[5] * qty
            discount = gross * promotions[promo - 1][3]
            sales.append((d, product[0], store[0], promo, qty, product[5], product[6], money(gross), money(discount),
                          money(gross - discount), money(product[6] * qty)))
    tables = [
        calendar(),
        Table("d_produtos", [Col("id_produto", "int", key=True), Col("produto"), Col("subcategoria"), Col("categoria"), Col("marca"),
                             Col("preco_unitario", "money"), Col("custo_unitario", "money")], products),
        Table("d_lojas", [Col("id_loja", "int", key=True), Col("loja"), Col("tipo_loja"), Col("cidade"), Col("estado"), Col("regiao")],
              stores),
        Table("d_promocoes", [Col("id_promocao", "int", key=True), Col("promocao"), Col("tipo"),
                              Col("percentual_desconto", "num", fmt="0%")], promotions),
        Table("f_vendas", [Col("data", "date"), Col("id_produto", "int", key=True), Col("id_loja", "int", key=True),
                           Col("id_promocao", "int", key=True), Col("quantidade", "int"), Col("preco_unitario", "money"),
                           Col("custo_unitario", "money"), Col("valor_bruto", "money"), Col("desconto", "money"),
                           Col("valor_liquido", "money"), Col("custo_total", "money")], sales),
    ]
    m = [
        Measure("vendas_brutas", "SUM('f_vendas'[valor_bruto])", "R$ #,0"),
        Measure("descontos", "SUM('f_vendas'[desconto])", "R$ #,0"),
        Measure("vendas_liquidas", "SUM('f_vendas'[valor_liquido])", "R$ #,0"),
        Measure("custo", "SUM('f_vendas'[custo_total])", "R$ #,0"),
        Measure("margem", "[vendas_liquidas] - [custo]", "R$ #,0"),
        Measure("margem_pct", "DIVIDE([margem], [vendas_liquidas])", "0.0%"),
        Measure("unidades", "SUM('f_vendas'[quantidade])", "#,0"),
        Measure("preco_medio", "DIVIDE([vendas_liquidas], [unidades])", "R$ #,0.00"),
        Measure("vendas_ano_anterior", "CALCULATE([vendas_liquidas], DATEADD('calendario'[data], -1, YEAR))", "R$ #,0"),
        Measure("var_ano_anterior", "DIVIDE([vendas_liquidas] - [vendas_ano_anterior], [vendas_ano_anterior])", "+0.0%;-0.0%;0.0%"),
        Measure("pct_promocao", "DIVIDE(CALCULATE([vendas_liquidas], 'd_promocoes'[tipo] <> \"Sem promoção\"), [vendas_liquidas])",
                "0.0%"),
    ]
    m += [
        Measure("html_header", html.header("Análise de Varejo", "Vendas, margem e promoções por loja, região e produto",
                                           "MAX('f_vendas'[data])"), folder="HTML"),
        Measure("html_kpis", html.kpis([
            ("Vendas líquidas", "[vendas_liquidas]", "R$ #,0", 'FORMAT([unidades], "#,0") & " unidades"'),
            ("Margem", "[margem]", "R$ #,0", '"vendas líquidas - custo"'),
            ("Margem %", "[margem_pct]", "0.0%", '"sobre vendas líquidas"'),
            ("Preço médio", "[preco_medio]", "R$ #,0.00", '"por unidade"'),
            ("Vs. ano anterior", "[var_ano_anterior]", "+0.0%;-0.0%;0.0%", 'FORMAT([vendas_ano_anterior], "R$ #,0") & " no ano anterior"'),
        ]), folder="HTML"),
        Measure("html_kpis_promo", html.kpis([
            ("Vendas brutas", "[vendas_brutas]", "R$ #,0", '"antes de descontos"'),
            ("Descontos", "[descontos]", "R$ #,0", 'FORMAT(DIVIDE([descontos], [vendas_brutas]), "0.0%") & " das vendas brutas"'),
            ("Com promoção", "[pct_promocao]", "0.0%", '"das vendas líquidas"'),
            ("Margem %", "[margem_pct]", "0.0%", '"após descontos"'),
        ]), folder="HTML"),
        Measure("html_mensal", html.timeseries("Vendas líquidas x ano anterior", MONTH_KEY, MONTH_LABEL,
                                               [("Vendas líquidas", "[vendas_liquidas]", "#2563eb", "bar"),
                                                ("Ano anterior", "[vendas_ano_anterior]", "#94a3b8", "line")], "R$ #,0"), folder="HTML"),
        Measure("html_categorias", html.bars("Vendas por categoria", "'d_produtos'[categoria]", "[vendas_liquidas]", "R$ #,0"),
                folder="HTML"),
        Measure("html_regioes", html.donut("Vendas por região", "'d_lojas'[regiao]", "[vendas_liquidas]", "R$ #,0", "vendas"),
                folder="HTML"),
        Measure("html_produtos", html.bars("Top 10 produtos", "'d_produtos'[produto]", "[vendas_liquidas]", "R$ #,0", top=10,
                                           tone="#7c3aed"), folder="HTML"),
        Measure("html_promocoes", html.bars("Vendas por promoção", "'d_promocoes'[promocao]", "[vendas_liquidas]", "R$ #,0",
                                            tone="#db2777"), folder="HTML"),
        Measure("html_tipos_promo", html.donut("Tipo de promoção", "'d_promocoes'[tipo]", "[vendas_liquidas]", "R$ #,0", "vendas"),
                folder="HTML"),
        Measure("html_promo_tabela", html.table("Resultado por promoção", [("'d_promocoes'[promocao]", "Promoção"),
                                                                           ("'d_promocoes'[tipo]", "Tipo")], [
            ("Vendas líquidas", "[vendas_liquidas]", "R$ #,0"), ("Descontos", "[descontos]", "R$ #,0"),
            ("Unidades", "[unidades]", "#,0"), ("Margem %", "[margem_pct]", "0.0%")]), folder="HTML"),
    ]
    slicers = [YEAR, Slicer("d_produtos", "categoria", "Categoria"), Slicer("d_lojas", "regiao", "Região")]
    return Project(
        "vendas", "analise_varejo", "Análise de Varejo",
        "Retail analysis on a star schema: net sales, margin and year-over-year change by product, store and region, plus promotions.",
        tables,
        [("f_vendas.id_produto", "d_produtos.id_produto"), ("f_vendas.id_loja", "d_lojas.id_loja"),
         ("f_vendas.id_promocao", "d_promocoes.id_promocao"), ("f_vendas.data", "calendario.data")],
        m,
        [Page("Visão geral", "html_header", "html_kpis",
              [Html("html_mensal"), Html("html_categorias"), Html("html_regioes"), Html("html_produtos")], slicers),
         Page("Promoções", "html_header", "html_kpis_promo",
              [Html("html_promocoes"), Html("html_tipos_promo"), Html("html_promo_tabela", span=2)], slicers)],
    )
