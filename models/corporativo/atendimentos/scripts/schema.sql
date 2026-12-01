-- Atendimentos: SQLite schema of data/atendimentos.sqlite (synthetic data).
-- The Power BI model loads these tables through Power Query (see powerbi/connection.pq).

-- calendario: calculated in the Power BI model (DAX), not stored in the database.
CREATE TABLE "tb_atendimentos" (
    "id" INTEGER,
    "id_cliente" TEXT,
    "bot" TEXT,
    "data" DATE,
    "novo_cliente" TEXT
);

CREATE TABLE "tb_contato_inicial" (
    "id" INTEGER,
    "motivo" TEXT,
    "menu" TEXT,
    "data" DATE
);

CREATE TABLE "tb_interacoes_ia" (
    "id" INTEGER,
    "tag" TEXT,
    "data" DATE
);

CREATE TABLE "tb_servicos" (
    "id" INTEGER,
    "servico" TEXT,
    "data" DATE
);

CREATE TABLE "tb_atendimento_humano" (
    "id" INTEGER,
    "tipo" TEXT,
    "tempo_resposta_min" REAL,
    "data_resposta" DATE
);

CREATE TABLE "tb_contato_final" (
    "id" INTEGER,
    "resolvido" TEXT,
    "data" DATE
);

CREATE TABLE "tb_avaliacoes" (
    "id" INTEGER,
    "nota" INTEGER,
    "avaliacao" TEXT,
    "data" DATE
);

-- Relationships in the Power BI model (many -> one):
--   tb_contato_inicial.id -> tb_atendimentos.id
--   tb_interacoes_ia.id -> tb_atendimentos.id
--   tb_servicos.id -> tb_atendimentos.id
--   tb_atendimento_humano.id -> tb_atendimentos.id
--   tb_contato_final.id -> tb_atendimentos.id
--   tb_avaliacoes.id -> tb_atendimentos.id
--   tb_atendimentos.data -> calendario.data
