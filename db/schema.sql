-- Schema for the Enterprise AI Knowledge Assistant.
--
-- Local setup with Docker (choose your own throwaway password; never commit it):
--   docker run -d --name kb-postgres \
--     -e POSTGRES_USER=kb_user -e POSTGRES_PASSWORD=<local-password> \
--     -e POSTGRES_DB=knowledge_base -p 127.0.0.1:5432:5432 \
--     -v kb_pgdata:/var/lib/postgresql/data pgvector/pgvector:pg17
--   docker exec -i kb-postgres psql -U kb_user -d knowledge_base < db/schema.sql
--   export DATABASE_URL="postgresql://kb_user:<local-password>@127.0.0.1:5432/knowledge_base"
--
-- The embedding size (384) must match the output size of the embedding model.

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS documents (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    filename      TEXT NOT NULL,
    content_type  TEXT NOT NULL,
    size_bytes    INTEGER NOT NULL CHECK (size_bytes >= 0),
    uploaded_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS chunks (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    document_id  BIGINT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index  INTEGER NOT NULL CHECK (chunk_index >= 0),
    content      TEXT NOT NULL,
    embedding    vector(384) NOT NULL,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (document_id, chunk_index)
);
