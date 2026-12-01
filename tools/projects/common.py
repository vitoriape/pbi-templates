"""Helpers shared by the project definitions: calendar table, seeded randomness and common slicers."""
from __future__ import annotations

import random
from datetime import date, timedelta

from templating.model import Col, Slicer, Table

MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
START, END = date(2024, 1, 1), date(2025, 12, 31)

# Monthly axis used by every time series.
MONTH_KEY, MONTH_LABEL = "'calendario'[ano_mes_num]", "'calendario'[mes_ano]"
YEAR = Slicer("calendario", "ano", "Ano")


def rng(seed: str) -> random.Random:
    """Seeded per project, so the synthetic data is identical on every build."""
    return random.Random(seed)


def days(start: date = START, end: date = END):
    current = start
    while current <= end:
        yield current
        current += timedelta(days=1)


def calendar(start: date = START, end: date = END) -> Table:
    rows = [(d, d.year, d.month, MONTHS[d.month - 1], d.year * 100 + d.month, f"{MONTHS[d.month - 1]}/{str(d.year)[2:]}")
            for d in days(start, end)]
    return Table("calendario", [
        Col("data", "date"),
        Col("ano", "int", key=True, fmt="0"),
        Col("mes_num", "int", key=True, fmt="0", hidden=True),
        Col("mes", sort_by="mes_num"),
        Col("ano_mes_num", "int", key=True, fmt="0", hidden=True),
        Col("mes_ano", sort_by="ano_mes_num"),
    ], rows, calendar=True)


def weighted(r: random.Random, options: dict):
    return r.choices(list(options), weights=list(options.values()))[0]


def random_date(r: random.Random, start: date = START, end: date = END) -> date:
    return start + timedelta(days=r.randint(0, (end - start).days))


def money(value: float) -> float:
    return round(value, 2)
