-- Análise de Varejo: SQLite schema of data/analise_varejo.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "d_produtos" (
    "id_produto" INTEGER,
    "produto" TEXT,
    "subcategoria" TEXT,
    "categoria" TEXT,
    "marca" TEXT,
    "preco_unitario" REAL,
    "custo_unitario" REAL
);

CREATE TABLE "d_lojas" (
    "id_loja" INTEGER,
    "loja" TEXT,
    "tipo_loja" TEXT,
    "cidade" TEXT,
    "estado" TEXT,
    "regiao" TEXT
);

CREATE TABLE "d_promocoes" (
    "id_promocao" INTEGER,
    "promocao" TEXT,
    "tipo" TEXT,
    "percentual_desconto" REAL
);

CREATE TABLE "f_vendas" (
    "data" DATE,
    "id_produto" INTEGER,
    "id_loja" INTEGER,
    "id_promocao" INTEGER,
    "quantidade" INTEGER,
    "preco_unitario" REAL,
    "custo_unitario" REAL,
    "valor_bruto" REAL,
    "desconto" REAL,
    "valor_liquido" REAL,
    "custo_total" REAL
);

-- Relationships in the Power BI model (many -> one):
--   f_vendas.id_produto -> d_produtos.id_produto
--   f_vendas.id_loja -> d_lojas.id_loja
--   f_vendas.id_promocao -> d_promocoes.id_promocao
--   f_vendas.data -> calendario.data
