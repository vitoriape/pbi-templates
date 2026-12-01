-- Inventário Bovino: SQLite schema of data/inventario_bovino.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_propriedades" (
    "propriedade" TEXT,
    "area_ha" REAL
);

CREATE TABLE "tb_bovinos" (
    "id_animal" INTEGER,
    "propriedade" TEXT,
    "regime" TEXT,
    "categoria" TEXT,
    "raca" TEXT,
    "sexo" TEXT,
    "peso_kg" REAL,
    "ua" REAL
);

CREATE TABLE "tb_inventario_mensal" (
    "data" DATE,
    "propriedade" TEXT,
    "cabecas" INTEGER,
    "ua" REAL
);

-- Relationships in the Power BI model (many -> one):
--   tb_bovinos.propriedade -> tb_propriedades.propriedade
--   tb_inventario_mensal.propriedade -> tb_propriedades.propriedade
--   tb_inventario_mensal.data -> calendario.data
