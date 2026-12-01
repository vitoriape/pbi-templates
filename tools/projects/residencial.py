"""Residencial business core: land subdivision (loteamento) sales map."""
from __future__ import annotations

from templating import html
from templating.model import Col, Html, Measure, Page, Project, Slicer, Table

from .common import MONTH_KEY, MONTH_LABEL, YEAR, calendar, money, random_date, rng, weighted

STATUS_COLOURS = {"Vendido": "#16a34a", "Reservado": "#f59e0b", "Disponível": "#2563eb"}


def loteamento() -> Project:
    r = rng("loteamento")
    lots = []
    lat0, lon0, step = -15.8000, -47.9000, 0.00011
    for block in range(12):
        bx, by = block % 4, block // 4
        zone = "Comercial" if by == 0 else "Misto" if bx == 3 else "Residencial"
        for row in range(4):
            for col in range(5):
                number = row * 5 + col + 1
                area = r.choice([250, 300, 300, 360, 360, 420, 480]) * (1.6 if zone == "Comercial" else 1)
                price_m2 = {"Residencial": 520, "Misto": 610, "Comercial": 780}[zone] * r.uniform(0.92, 1.12)
                status = weighted(r, {"Vendido": 55, "Reservado": 10, "Disponível": 35})
                sold = random_date(r) if status == "Vendido" else None
                lots.append((f"Q{block + 1:02d}-L{number:02d}", f"Quadra {block + 1:02d}", zone, round(area, 1),
                             round(area / 30, 1), money(price_m2), money(area * price_m2), status,
                             round(lat0 - (by * 5 + row) * step, 6), round(lon0 + (bx * 6 + col) * step, 6), sold))
    tables = [
        calendar(),
        Table("tb_lotes", [Col("lote"), Col("quadra"), Col("zona"), Col("area_m2", "num", fmt="#,0.0"), Col("frente_m", "num", fmt="#,0.0"),
                           Col("valor_m2", "money"), Col("valor_total", "money"), Col("status"),
                           Col("latitude", "num", fmt="0.000000"), Col("longitude", "num", fmt="0.000000"),
                           Col("data_venda", "date")], lots),
    ]
    m = [
        Measure("lotes", "COUNTROWS('tb_lotes')", "#,0"),
        Measure("vendidos", "CALCULATE(COUNTROWS('tb_lotes'), 'tb_lotes'[status] = \"Vendido\")", "#,0"),
        Measure("disponiveis", "CALCULATE(COUNTROWS('tb_lotes'), 'tb_lotes'[status] = \"Disponível\")", "#,0"),
        Measure("pct_vendido", "DIVIDE([vendidos], [lotes])", "0.0%"),
        Measure("vgv", "SUM('tb_lotes'[valor_total])", "R$ #,0"),
        Measure("vgv_vendido", "CALCULATE([vgv], 'tb_lotes'[status] = \"Vendido\")", "R$ #,0"),
        Measure("area_total", "SUM('tb_lotes'[area_m2])", "#,0 m²"),
        Measure("valor_m2_medio", "DIVIDE([vgv], [area_total])", "R$ #,0.00"),
    ]
    m += [
        Measure("html_header", html.header("Loteamento", "Mapa de lotes, vendas e valor geral de vendas (VGV)",
                                           "MAX('tb_lotes'[data_venda])"), folder="HTML"),
        Measure("html_kpis", html.kpis([
            ("Lotes", "[lotes]", "#,0", 'FORMAT([area_total], "#,0") & " m²"'),
            ("Vendidos", "[vendidos]", "#,0", 'FORMAT([disponiveis], "#,0") & " disponíveis"'),
            ("Vendido", "[pct_vendido]", "0.0%", '"dos lotes"'),
            ("VGV total", "[vgv]", "R$ #,0", 'FORMAT([valor_m2_medio], "R$ #,0") & "/m² em média"'),
            ("VGV vendido", "[vgv_vendido]", "R$ #,0", 'FORMAT(DIVIDE([vgv_vendido], [vgv]), "0%") & " do VGV"'),
        ]), folder="HTML"),
        Measure("html_mapa", html.scatter_map("Mapa de lotes", "tb_lotes", "longitude", "latitude", "status", "lote", STATUS_COLOURS),
                folder="HTML"),
        Measure("html_status", html.donut("Lotes por situação", "'tb_lotes'[status]", "[lotes]", "#,0", "lotes"), folder="HTML"),
        Measure("html_vendas", html.timeseries("VGV vendido por mês", MONTH_KEY, MONTH_LABEL,
                                               [("VGV vendido", "[vgv]", "#16a34a", "bar")], "R$ #,0"), folder="HTML"),
        Measure("html_quadras", html.table("Vendas por quadra", [("'tb_lotes'[quadra]", "Quadra"), ("'tb_lotes'[zona]", "Zona")], [
            ("VGV", "[vgv]", "R$ #,0"), ("Lotes", "[lotes]", "#,0"), ("Vendidos", "[vendidos]", "#,0"),
            ("% vendido", "[pct_vendido]", "0%")]), folder="HTML"),
    ]
    return Project(
        "residencial", "loteamento", "Loteamento",
        "Land subdivision sales: lot map coloured by status, sales value (VGV) by month, block and zone.",
        tables, [("tb_lotes.data_venda", "calendario.data")], m,
        [Page("Loteamento", "html_header", "html_kpis",
              [Html("html_mapa"), Html("html_status"), Html("html_vendas"), Html("html_quadras")],
              [Slicer("tb_lotes", "zona", "Zona"), Slicer("tb_lotes", "status", "Situação"), Slicer("tb_lotes", "quadra", "Quadra")])],
        notes=["The sales chart follows the calendar (sale date), so it only counts sold lots; the map and table show every lot."],
    )
