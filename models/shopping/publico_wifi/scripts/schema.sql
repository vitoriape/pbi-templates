-- Público do Wi-Fi: SQLite schema of data/publico_wifi.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_areas" (
    "id_area" TEXT,
    "area" TEXT,
    "cidade" TEXT,
    "zona" TEXT,
    "populacao" INTEGER,
    "latitude" REAL,
    "longitude" REAL
);

CREATE TABLE "tb_acessos" (
    "id_acesso" INTEGER,
    "data" DATE,
    "hora" INTEGER,
    "usuario" TEXT,
    "data_cadastro" DATE,
    "sexo" TEXT,
    "faixa_etaria" TEXT,
    "aparelho" TEXT,
    "id_area" TEXT
);

-- Relationships in the Power BI model (many -> one):
--   tb_acessos.id_area -> tb_areas.id_area
--   tb_acessos.data -> calendario.data
