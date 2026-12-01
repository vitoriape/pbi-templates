"""DP (people) business core: headcount and construction-site payroll."""
from __future__ import annotations

from datetime import date, timedelta

from templating import html
from templating.model import Col, Html, Measure, Page, Project, Slicer, Table

from .common import END, MONTH_KEY, MONTH_LABEL, YEAR, calendar, days, money, random_date, rng, weighted

UNITS = {"Unidade Centro": 40, "Unidade Norte": 25, "Unidade Sul": 20, "Unidade Leste": 15}


def _age_band(age: int) -> str:
    return "até 24" if age < 25 else "25 a 34" if age < 35 else "35 a 44" if age < 45 else "45 a 54" if age < 55 else "55 ou mais"


def _tenure_band(years: float) -> str:
    return "até 1 ano" if years < 1 else "1 a 3 anos" if years < 3 else "3 a 5 anos" if years < 5 else "5 a 10 anos" if years < 10 else "mais de 10 anos"


def headcount() -> Project:
    r = rng("headcount")
    groups = {"Operacional": (40, 2400), "Técnico": (20, 3800), "Analista": (18, 5600), "Coordenação": (10, 8200),
              "Gerência": (6, 13500), "Diretoria": (1, 24000)}
    people = []
    for n in range(1, 721):
        admitted = random_date(r, date(2012, 1, 1), date(2025, 12, 15))
        left = None
        if r.random() < 0.42:
            candidate = admitted + timedelta(days=r.randint(60, 3000))
            left = candidate if candidate <= END else None
        group = weighted(r, {k: v[0] for k, v in groups.items()})
        born = random_date(r, date(1962, 1, 1), date(2005, 6, 30))
        reference = left or END
        people.append((
            f"M{n:05d}", weighted(r, UNITS),
            weighted(r, {"Operações": 35, "Comercial": 18, "Logística": 15, "Administrativo": 12, "Financeiro": 8, "TI": 7, "RH": 5}),
            group, weighted(r, {"Feminino": 46, "Masculino": 54}), born, admitted, left,
            weighted(r, {"Pedido de demissão": 45, "Dispensa sem justa causa": 40, "Término de contrato": 15}) if left else None,
            weighted(r, {"CLT": 86, "Estágio": 6, "Aprendiz": 4, "Temporário": 4}),
            weighted(r, {"Fundamental": 10, "Médio": 45, "Superior": 35, "Pós-graduação": 10}),
            money(groups[group][1] * r.uniform(0.85, 1.3)), "Sim" if r.random() < 0.04 else "Não",
            _age_band((reference - born).days // 365), _tenure_band((reference - admitted).days / 365.25),
        ))
    tables = [
        calendar(date(2023, 1, 1)),
        Table("tb_colaboradores", [
            Col("matricula"), Col("unidade"), Col("centro_resultado"), Col("cargo_grupo"), Col("sexo"),
            Col("data_nascimento", "date"), Col("data_admissao", "date"), Col("data_desligamento", "date"),
            Col("motivo_desligamento"), Col("vinculo"), Col("escolaridade"), Col("salario", "money"), Col("pcd"),
            Col("faixa_etaria"), Col("faixa_tempo_casa")], people),
    ]
    active = ("FILTER('tb_colaboradores', 'tb_colaboradores'[data_admissao] <= _d && "
              "(ISBLANK('tb_colaboradores'[data_desligamento]) || 'tb_colaboradores'[data_desligamento] > _d))")
    m = [
        Measure("headcount", f"VAR _d = MAX('calendario'[data])\nRETURN COUNTROWS({active})", "#,0"),
        Measure("admissoes", "VAR _a = MIN('calendario'[data])\nVAR _b = MAX('calendario'[data])\n"
                "RETURN COUNTROWS(FILTER('tb_colaboradores', 'tb_colaboradores'[data_admissao] >= _a && 'tb_colaboradores'[data_admissao] <= _b))",
                "#,0"),
        Measure("desligamentos", "VAR _a = MIN('calendario'[data])\nVAR _b = MAX('calendario'[data])\n"
                "RETURN COUNTROWS(FILTER('tb_colaboradores', 'tb_colaboradores'[data_desligamento] >= _a && 'tb_colaboradores'[data_desligamento] <= _b))",
                "#,0"),
        Measure("turnover", "DIVIDE(([admissoes] + [desligamentos]) / 2, [headcount])", "0.0%"),
        Measure("folha_mensal", f"VAR _d = MAX('calendario'[data])\nRETURN SUMX({active}, 'tb_colaboradores'[salario])", "R$ #,0"),
        Measure("salario_medio", "DIVIDE([folha_mensal], [headcount])", "R$ #,0"),
        Measure("pct_feminino", "DIVIDE(CALCULATE([headcount], 'tb_colaboradores'[sexo] = \"Feminino\"), [headcount])", "0.0%"),
        Measure("pcd", "CALCULATE([headcount], 'tb_colaboradores'[pcd] = \"Sim\")", "#,0"),
    ]
    m += [
        Measure("html_header", html.header("Headcount", "Quadro de pessoal, admissões, desligamentos e turnover",
                                           "MAX('calendario'[data])"), folder="HTML"),
        Measure("html_kpis", html.kpis([
            ("Headcount", "[headcount]", "#,0", '"ativos no fim do período"'),
            ("Admissões", "[admissoes]", "#,0", '"no período"'),
            ("Desligamentos", "[desligamentos]", "#,0", '"no período"'),
            ("Turnover", "[turnover]", "0.0%", '"(admissões + desligamentos) / 2"'),
            ("Salário médio", "[salario_medio]", "R$ #,0", '"dos ativos"'),
        ]), folder="HTML"),
        Measure("html_kpis_quadro", html.kpis([
            ("Headcount", "[headcount]", "#,0", '"ativos"'),
            ("Folha mensal", "[folha_mensal]", "R$ #,0", '"salários dos ativos"'),
            ("Mulheres", "[pct_feminino]", "0.0%", '"do quadro"'),
            ("PcD", "[pcd]", "#,0", 'FORMAT(DIVIDE([pcd], [headcount]), "0.0%") & " do quadro"'),
        ]), folder="HTML"),
        Measure("html_evolucao", html.timeseries("Evolução do headcount", MONTH_KEY, MONTH_LABEL,
                                                 [("Headcount", "[headcount]", "#2563eb", "line")], "#,0"), folder="HTML"),
        Measure("html_movimentacao", html.timeseries("Admissões x desligamentos", MONTH_KEY, MONTH_LABEL,
                                                     [("Admissões", "[admissoes]", "#16a34a", "bar"),
                                                      ("Desligamentos", "[desligamentos]", "#dc2626", "bar")], "#,0"), folder="HTML"),
        Measure("html_centro", html.bars("Headcount por centro de resultado", "'tb_colaboradores'[centro_resultado]", "[headcount]",
                                         "#,0"), folder="HTML"),
        Measure("html_vinculo", html.donut("Vínculo empregatício", "'tb_colaboradores'[vinculo]", "[headcount]", "#,0", "ativos"),
                folder="HTML"),
        Measure("html_cargo", html.bars("Headcount por grupo de cargo", "'tb_colaboradores'[cargo_grupo]", "[headcount]", "#,0",
                                        tone="#7c3aed"), folder="HTML"),
        Measure("html_idade", html.bars("Faixa etária", "'tb_colaboradores'[faixa_etaria]", "[headcount]", "#,0", tone="#0891b2"),
                folder="HTML"),
        Measure("html_tempo_casa", html.donut("Tempo de casa", "'tb_colaboradores'[faixa_tempo_casa]", "[headcount]", "#,0", "ativos"),
                folder="HTML"),
        Measure("html_unidades", html.table("Quadro por unidade", [("'tb_colaboradores'[unidade]", "Unidade")], [
            ("Headcount", "[headcount]", "#,0"), ("Salário médio", "[salario_medio]", "R$ #,0"), ("Mulheres", "[pct_feminino]", "0.0%"),
            ("Turnover", "[turnover]", "0.0%")]), folder="HTML"),
    ]
    slicers = [YEAR, Slicer("tb_colaboradores", "unidade", "Unidade"), Slicer("tb_colaboradores", "centro_resultado", "Centro de resultado")]
    return Project(
        "dp", "headcount", "Headcount",
        "People analytics: headcount over time, hires and exits, turnover, salaries and workforce profile by unit.",
        tables, [], m,
        [Page("Headcount", "html_header", "html_kpis",
              [Html("html_evolucao"), Html("html_movimentacao"), Html("html_centro"), Html("html_vinculo")], slicers),
         Page("Quadro de pessoal", "html_header", "html_kpis_quadro",
              [Html("html_cargo"), Html("html_idade"), Html("html_tempo_casa"), Html("html_unidades")], slicers)],
        notes=["Headcount is measured at the last date of the selected period; the calendar is not related to the employee "
               "table, so each measure reads the period dates itself."],
    )


def folha_de_obra() -> Project:
    r = rng("folha_de_obra")
    projects = {"Obra Residencial A": 35, "Obra Comercial B": 30, "Infraestrutura C": 20, "Reforma D": 15}
    cost_centres = {"Fundação": "Execução", "Estrutura": "Execução", "Alvenaria": "Execução", "Instalações": "Execução",
                    "Acabamento": "Execução", "Administração de obra": "Apoio"}
    roles = {"Servente": (30, 120), "Pedreiro": (22, 190), "Carpinteiro": (12, 200), "Armador": (10, 195), "Eletricista": (8, 230),
             "Encarregado": (5, 310), "Mestre de obras": (2, 420)}
    workers = [(f"COL-{n:04d}", weighted(r, {k: v[0] for k, v in roles.items()})) for n in range(1, 181)]
    rows, entry = [], 0
    for week in days():
        if week.weekday() != 0:
            continue
        for worker, role in r.sample(workers, r.randint(70, 110)):
            entry += 1
            worked = r.randint(3, 6)
            daily = roles[role][1] * r.uniform(0.95, 1.1)
            total_daily = daily * worked
            overtime = total_daily * r.uniform(0, 0.12)
            food, fuel = worked * r.uniform(22, 30), r.uniform(0, 60)
            material = r.uniform(0, 400) if r.random() < 0.3 else 0
            taxes = (total_daily + overtime) * 0.2
            other = r.uniform(0, 40)
            centre = r.choice(list(cost_centres))
            rows.append((entry, week, f"{week.month:02d}/{week.year}", weighted(r, projects), centre, cost_centres[centre], role,
                         weighted(r, {"Diária": 55, "Empreitada": 25, "Mensalista": 20}), worker, worked, money(daily),
                         money(total_daily), money(overtime), money(food), money(fuel), money(material), money(taxes), money(other),
                         money(total_daily + overtime + food + fuel + material + taxes + other)))
    tables = [
        calendar(),
        Table("tb_folha", [
            Col("id_lancamento", "int", key=True), Col("semana", "date"), Col("periodo"), Col("projeto"), Col("centro_custos"),
            Col("cc_superior"), Col("funcao"), Col("tipo_pagamento"), Col("colaborador"), Col("dias_trabalhados", "int"),
            Col("custo_diaria", "money"), Col("total_diaria", "money"), Col("hora_extra", "money"), Col("alimentacao", "money"),
            Col("combustivel", "money"), Col("material", "money"), Col("impostos", "money"), Col("outros", "money"),
            Col("total", "money")], rows),
    ]
    m = [
        Measure("total_geral", "SUM('tb_folha'[total])", "R$ #,0"),
        Measure("mao_de_obra", "SUM('tb_folha'[total_diaria]) + SUM('tb_folha'[hora_extra])", "R$ #,0"),
        Measure("demais_custos", "[total_geral] - [mao_de_obra]", "R$ #,0"),
        Measure("dias_trabalhados", "SUM('tb_folha'[dias_trabalhados])", "#,0"),
        Measure("custo_medio_dia", "DIVIDE([mao_de_obra], [dias_trabalhados])", "R$ #,0.00"),
        Measure("colaboradores", "DISTINCTCOUNT('tb_folha'[colaborador])", "#,0"),
        Measure("material", "SUM('tb_folha'[material])", "R$ #,0"),
        Measure("alimentacao", "SUM('tb_folha'[alimentacao])", "R$ #,0"),
        Measure("combustivel", "SUM('tb_folha'[combustivel])", "R$ #,0"),
        Measure("impostos", "SUM('tb_folha'[impostos])", "R$ #,0"),
        Measure("hora_extra", "SUM('tb_folha'[hora_extra])", "R$ #,0"),
    ]
    m += [
        Measure("html_header", html.header("Folha de Obra", "Custos de mão de obra por projeto, centro de custos e função",
                                           "MAX('tb_folha'[semana])"), folder="HTML"),
        Measure("html_kpis", html.kpis([
            ("Total geral", "[total_geral]", "R$ #,0", '"todos os custos da folha"'),
            ("Mão de obra", "[mao_de_obra]", "R$ #,0", 'FORMAT(DIVIDE([mao_de_obra], [total_geral]), "0%") & " do total"'),
            ("Dias trabalhados", "[dias_trabalhados]", "#,0", '"diárias pagas"'),
            ("Custo médio/dia", "[custo_medio_dia]", "R$ #,0.00", '"mão de obra por diária"'),
            ("Colaboradores", "[colaboradores]", "#,0", '"distintos no período"'),
        ]), folder="HTML"),
        Measure("html_kpis_custos", html.kpis([
            ("Material", "[material]", "R$ #,0", '"compras na obra"'),
            ("Alimentação", "[alimentacao]", "R$ #,0", '"refeições"'),
            ("Combustível", "[combustivel]", "R$ #,0", '"deslocamentos"'),
            ("Impostos", "[impostos]", "R$ #,0", '"encargos"'),
            ("Hora extra", "[hora_extra]", "R$ #,0", '"adicional"'),
        ]), folder="HTML"),
        Measure("html_mensal", html.timeseries("Custo mensal", MONTH_KEY, MONTH_LABEL,
                                               [("Mão de obra", "[mao_de_obra]", "#2563eb", "bar"),
                                                ("Demais custos", "[demais_custos]", "#f59e0b", "bar")], "R$ #,0"), folder="HTML"),
        Measure("html_projeto", html.bars("Total por projeto", "'tb_folha'[projeto]", "[total_geral]", "R$ #,0"), folder="HTML"),
        Measure("html_funcao", html.bars("Mão de obra por função", "'tb_folha'[funcao]", "[mao_de_obra]", "R$ #,0", tone="#16a34a"),
                folder="HTML"),
        Measure("html_pagamento", html.donut("Tipo de pagamento", "'tb_folha'[tipo_pagamento]", "[total_geral]", "R$ #,0", "total"),
                folder="HTML"),
        Measure("html_centros", html.table("Custos por centro de custos", [("'tb_folha'[cc_superior]", "Grupo"),
                                                                           ("'tb_folha'[centro_custos]", "Centro de custos")], [
            ("Total", "[total_geral]", "R$ #,0"), ("Mão de obra", "[mao_de_obra]", "R$ #,0"), ("Material", "[material]", "R$ #,0"),
            ("Dias", "[dias_trabalhados]", "#,0")]), folder="HTML"),
        Measure("html_colaboradores", html.table("Maiores custos por colaborador", [("'tb_folha'[colaborador]", "Colaborador"),
                                                                                   ("'tb_folha'[funcao]", "Função")], [
            ("Total", "[total_geral]", "R$ #,0"), ("Dias", "[dias_trabalhados]", "#,0"), ("Custo/dia", "[custo_medio_dia]", "R$ #,0.00")],
            top=30), folder="HTML"),
    ]
    slicers = [YEAR, Slicer("tb_folha", "projeto", "Projeto"), Slicer("tb_folha", "centro_custos", "Centro de custos")]
    return Project(
        "dp", "folha_de_obra", "Folha de Obra",
        "Construction-site payroll: weekly labour cost, overtime and site expenses by project, cost centre, role and payment type.",
        tables, [("tb_folha.semana", "calendario.data")], m,
        [Page("Geral", "html_header", "html_kpis",
              [Html("html_mensal"), Html("html_projeto"), Html("html_funcao"), Html("html_pagamento")], slicers),
         Page("Detalhamento", "html_header", "html_kpis_custos", [Html("html_centros"), Html("html_colaboradores")], slicers)],
    )
