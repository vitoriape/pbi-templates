-- Demonstrativo de Resultado: SQLite schema of data/resultado_financeiro.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_caixa" (
    "lancamento" INTEGER,
    "empresa" TEXT,
    "filial" TEXT,
    "centro_custo" TEXT,
    "projeto" TEXT,
    "grupo_caixa" TEXT,
    "subgrupo" TEXT,
    "dre_tipo" TEXT,
    "variacao" TEXT,
    "contraparte" TEXT,
    "dt_vencimento" DATE,
    "dt_pagamento" DATE,
    "valor" REAL
);

-- Relationships in the Power BI model (many -> one):
--   tb_caixa.dt_pagamento -> calendario.data
