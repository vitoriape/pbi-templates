-- Resultado da Estação de Monta: SQLite schema of data/resultado_estacao.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_estacoes" (
    "estacao" TEXT,
    "inicio" DATE,
    "fim" DATE
);

CREATE TABLE "tb_matrizes" (
    "id_matriz" INTEGER,
    "categoria" TEXT,
    "raca" TEXT,
    "lote" TEXT,
    "escore_corporal" REAL
);

CREATE TABLE "tb_estacao" (
    "id_matriz" INTEGER,
    "estacao" TEXT,
    "protocolo" TEXT,
    "data_inicio" DATE,
    "data_diagnostico" DATE,
    "diagnostico" TEXT
);

CREATE TABLE "tb_partos" (
    "id_matriz" INTEGER,
    "estacao" TEXT,
    "data_parto" DATE,
    "sexo_bezerro" TEXT,
    "peso_nascer" REAL,
    "situacao" TEXT
);

-- Relationships in the Power BI model (many -> one):
--   tb_estacao.id_matriz -> tb_matrizes.id_matriz
--   tb_partos.id_matriz -> tb_matrizes.id_matriz
--   tb_estacao.estacao -> tb_estacoes.estacao
--   tb_partos.estacao -> tb_estacoes.estacao
--   tb_partos.data_parto -> calendario.data
