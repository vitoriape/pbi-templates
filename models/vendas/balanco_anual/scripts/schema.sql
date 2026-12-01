-- Balanço Anual de Vendas: SQLite schema of data/balanco_anual.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_produtos" (
    "id_produto" INTEGER,
    "produto" TEXT,
    "categoria" TEXT,
    "preco_lista" REAL
);

CREATE TABLE "tb_lojas" (
    "loja" TEXT
);

CREATE TABLE "tb_vendas" (
    "id_venda" INTEGER,
    "data" DATE,
    "id_produto" INTEGER,
    "loja" TEXT,
    "quantidade" INTEGER,
    "faturamento" REAL,
    "custo" REAL
);

CREATE TABLE "tb_metas" (
    "data" DATE,
    "loja" TEXT,
    "meta" REAL
);

-- Relationships in the Power BI model (many -> one):
--   tb_vendas.id_produto -> tb_produtos.id_produto
--   tb_vendas.loja -> tb_lojas.loja
--   tb_vendas.data -> calendario.data
--   tb_metas.loja -> tb_lojas.loja
--   tb_metas.data -> calendario.data
