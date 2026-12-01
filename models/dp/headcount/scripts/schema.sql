-- Headcount: SQLite schema of data/headcount.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_colaboradores" (
    "matricula" TEXT,
    "unidade" TEXT,
    "centro_resultado" TEXT,
    "cargo_grupo" TEXT,
    "sexo" TEXT,
    "data_nascimento" DATE,
    "data_admissao" DATE,
    "data_desligamento" DATE,
    "motivo_desligamento" TEXT,
    "vinculo" TEXT,
    "escolaridade" TEXT,
    "salario" REAL,
    "pcd" TEXT,
    "faixa_etaria" TEXT,
    "faixa_tempo_casa" TEXT
);

