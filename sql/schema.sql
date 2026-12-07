-- Northgate Assistant — database schema
-- Paste this into the Supabase SQL editor and run it.
-- HISTORICAL (superseded): the live rules table is chunks_v2 (sql/007_chunks_v2.sql).
-- `chunks` and `match_chunks` were dropped after Phase 8 (sql/008_drop_old_tables.sql);
-- do not re-run this file on the live database.
-- Safe to re-run: every statement uses IF NOT EXISTS / OR REPLACE.

-- 1. Enable pgvector (provides the `vector` type and distance operators).
create extension if not exists vector;

-- 2. Handbook chunks. One row per handbook rule.
--    embedding is a 1024-dim vector (voyage-4-lite default output dimension).
--    rule_id is unique so ingest can upsert (re-running updates in place).
create table if not exists chunks (
    id          bigint generated always as identity primary key,
    rule_id     text not null unique,
    title       text not null,
    content     text not null,
    embedding   vector(1024) not null,
    created_at  timestamptz not null default now()
);

-- 3. No approximate index. For a handbook of this size, exact search (a
--    sequential scan over the chunks) is both correct and fast, and it always
--    returns the true closest rule. An ivfflat index on very few rows silently
--    returns no matches for most queries (it scans only the nearest centroid
--    list), so we deliberately avoid it here.
--    If the corpus ever grows into the thousands, add an HNSW index instead:
--        create index on chunks using hnsw (embedding vector_cosine_ops);
drop index if exists chunks_embedding_idx;

-- 4. Similarity search used by rag/answer.py.
--    Returns the closest chunks to a query embedding, with a cosine
--    similarity score in [0, 1] (1 = identical direction).
create or replace function match_chunks(
    query_embedding vector(1024),
    match_count int default 1
)
returns table (
    id        bigint,
    rule_id   text,
    title     text,
    content   text,
    similarity float
)
language sql
stable
as $$
    select
        c.id,
        c.rule_id,
        c.title,
        c.content,
        1 - (c.embedding <=> query_embedding) as similarity
    from chunks c
    order by c.embedding <=> query_embedding
    limit match_count;
$$;
