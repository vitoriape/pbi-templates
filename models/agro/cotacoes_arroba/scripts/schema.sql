-- Cotações da Arroba: SQLite schema of data/cotacoes_arroba.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_indicador" (
    "data" DATE,
    "vlr_real" REAL,
    "vlr_dolar" REAL
);

CREATE TABLE "tb_cambio" (
    "data" DATE,
    "vlr_atual" REAL
);

CREATE TABLE "tb_regional" (
    "data" DATE,
    "tipo" TEXT,
    "vlr_minimo" REAL,
    "vlr_medio" REAL,
    "vlr_maximo" REAL
);

-- Relationships in the Power BI model (many -> one):
--   tb_indicador.data -> calendario.data
--   tb_cambio.data -> calendario.data
--   tb_regional.data -> calendario.data
