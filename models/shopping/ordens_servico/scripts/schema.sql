-- Ordens de Serviço: SQLite schema of data/ordens_servico.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_os" (
    "id_os" TEXT,
    "tipo" TEXT,
    "prestador" TEXT,
    "setor" TEXT,
    "lojista" TEXT,
    "dt_cadastro" DATE,
    "dt_inicio" DATE,
    "dt_prazo" DATE,
    "dt_conclusao" DATE,
    "status" TEXT
);

CREATE TABLE "tb_os_autorizados" (
    "id_os" TEXT,
    "nome" TEXT,
    "documento" TEXT,
    "prestador" TEXT
);

-- Relationships in the Power BI model (many -> one):
--   tb_os.dt_cadastro -> calendario.data
--   tb_os_autorizados.id_os -> tb_os.id_os
