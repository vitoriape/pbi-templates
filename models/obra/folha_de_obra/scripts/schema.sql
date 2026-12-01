-- Folha de Obra: SQLite schema of data/folha_de_obra.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_folha" (
    "id_lancamento" INTEGER,
    "semana" DATE,
    "periodo" TEXT,
    "projeto" TEXT,
    "centro_custos" TEXT,
    "cc_superior" TEXT,
    "funcao" TEXT,
    "tipo_pagamento" TEXT,
    "colaborador" TEXT,
    "dias_trabalhados" INTEGER,
    "custo_diaria" REAL,
    "total_diaria" REAL,
    "hora_extra" REAL,
    "alimentacao" REAL,
    "combustivel" REAL,
    "material" REAL,
    "impostos" REAL,
    "outros" REAL,
    "total" REAL
);

-- Relationships in the Power BI model (many -> one):
--   tb_folha.semana -> calendario.data
