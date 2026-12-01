-- Resultado da Desmama: SQLite schema of data/resultado_desmama.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_rebanho" (
    "id_animal" INTEGER,
    "brinco" TEXT,
    "raca" TEXT,
    "sexo" TEXT,
    "manejo" TEXT,
    "nascimento" DATE,
    "valor_aquisicao" REAL
);

CREATE TABLE "tb_desmame" (
    "id_animal" INTEGER,
    "previsao_desmame" DATE,
    "data_venda" DATE,
    "peso_venda" REAL,
    "preco_kg" REAL,
    "valor_venda" REAL
);

CREATE TABLE "tb_baixas" (
    "id_animal" INTEGER,
    "data" DATE,
    "causa" TEXT
);

-- Relationships in the Power BI model (many -> one):
--   tb_desmame.id_animal -> tb_rebanho.id_animal
--   tb_baixas.id_animal -> tb_rebanho.id_animal
--   tb_desmame.data_venda -> calendario.data
--   tb_baixas.data -> calendario.data
