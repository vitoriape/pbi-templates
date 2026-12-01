-- Resultado do Shopping: SQLite schema of data/resultado_shopping.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_lojistas" (
    "id_lojista" INTEGER,
    "lojista" TEXT,
    "segmento" TEXT,
    "luc" TEXT,
    "area_m2" REAL,
    "risco" REAL
);

CREATE TABLE "tb_resultado" (
    "data" DATE,
    "cenario" TEXT,
    "receita" REAL,
    "despesa" REAL
);

CREATE TABLE "tb_cobranca" (
    "data" DATE,
    "id_lojista" INTEGER,
    "faturado" REAL,
    "recebido" REAL,
    "recuperado" REAL
);

CREATE TABLE "tb_consumo" (
    "data" DATE,
    "utilidade" TEXT,
    "cenario" TEXT,
    "quantidade" REAL,
    "custo" REAL
);

-- Relationships in the Power BI model (many -> one):
--   tb_resultado.data -> calendario.data
--   tb_cobranca.data -> calendario.data
--   tb_cobranca.id_lojista -> tb_lojistas.id_lojista
--   tb_consumo.data -> calendario.data
