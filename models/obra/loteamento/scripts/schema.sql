-- Loteamento: SQLite schema of data/loteamento.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_lotes" (
    "lote" TEXT,
    "quadra" TEXT,
    "zona" TEXT,
    "area_m2" REAL,
    "frente_m" REAL,
    "valor_m2" REAL,
    "valor_total" REAL,
    "status" TEXT,
    "latitude" REAL,
    "longitude" REAL,
    "data_venda" DATE,
    "poligono" TEXT
);

CREATE TABLE "tb_areas" (
    "nome" TEXT,
    "zona" TEXT,
    "area_m2" REAL,
    "latitude" REAL,
    "longitude" REAL,
    "poligono" TEXT
);

CREATE TABLE "tb_loteamentos" (
    "codigo" TEXT,
    "nome" TEXT,
    "situacao" TEXT,
    "fechamento" TEXT,
    "tipologia" TEXT,
    "ano_alvara" INTEGER,
    "lotes_cadastro" INTEGER,
    "poligono" TEXT
);

CREATE TABLE "tb_vendas" (
    "lote" TEXT,
    "data_venda" DATE,
    "tipo_pessoa" TEXT,
    "sexo" TEXT,
    "faixa_renda" TEXT,
    "setor_economico" TEXT,
    "cidade_comprador" TEXT,
    "imobiliaria" TEXT,
    "corretor" TEXT,
    "plano" TEXT,
    "parcelas" INTEGER,
    "valor_ato" REAL,
    "valor_parcela" REAL
);

CREATE TABLE "tb_recebiveis" (
    "lote" TEXT,
    "parcela" INTEGER,
    "vencimento" DATE,
    "ano" INTEGER,
    "valor" REAL,
    "situacao" TEXT
);

-- Relationships in the Power BI model (many -> one):
--   tb_lotes.data_venda -> calendario.data
--   tb_vendas.lote -> tb_lotes.lote
--   tb_recebiveis.lote -> tb_lotes.lote
