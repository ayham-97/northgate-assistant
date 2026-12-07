-- Northgate Assistant — migration 007: chunks_v2 + hybrid_search_v4 (blue-green switch).
-- The live table for contextual retrieval (Phase 6 experiment 5, version C). `chunks`,
-- `hybrid_search` and `hybrid_search_v2` are left untouched for rollback until after
-- Phase 8; `chunks_exp` / `hybrid_search_v3` stay experiment-only.
-- chunks_v2: `content` is the rule text the answer step receives (no "Applies when");
-- `context` is the generated retrieval context (required); `context_key` is a hash of
-- the rule text the context was written for, so ingest reuses a stored context while
-- the rule is unchanged; `context_model` / `context_prompt_version` record what wrote it.
-- The keyword column indexes title (weight A) and context + content (weight B); the
-- embedding is made from context + content by rag.ingest.
-- RLS on with no policies: only the service key (server side) can read or write it.
-- hybrid_search_v4: identical to hybrid_search_v2/v3 (weighted RRF, named rule first),
-- reading chunks_v2. Safe to re-run.

create table if not exists chunks_v2 (
    id                     bigint generated always as identity primary key,
    rule_id                text not null unique,
    title                  text not null,
    content                text not null,
    context                text not null,
    context_key            text not null,
    context_model          text,
    context_prompt_version text,
    embedding              vector(1024) not null,
    created_at             timestamptz not null default now(),
    fts                    tsvector generated always as (
        setweight(to_tsvector('english', coalesce(title, '')), 'A') ||
        setweight(to_tsvector('english', coalesce(context, '') || ' ' || coalesce(content, '')), 'B')
    ) stored
);

alter table chunks_v2 enable row level security;

create index if not exists chunks_v2_fts_idx on chunks_v2 using gin (fts);

create or replace function hybrid_search_v4(
    query_text      text,
    query_embedding vector(1024),
    match_count     int default 5,
    candidate_count int default 20,
    rrf_k           int default 60,
    vector_weight   float default 1.0,
    keyword_weight  float default 1.0
)
returns table (
    id            bigint,
    rule_id       text,
    title         text,
    content       text,
    similarity    float,
    vector_rank   int,
    keyword_rank  int,
    fused_score   float,
    named         boolean
)
language sql
stable
as $$
    with
    q as (
        select to_tsquery(
            'english',
            replace(plainto_tsquery('english', query_text)::text, '&', '|')
        ) as tsq
    ),
    vector_hits as (
        select
            c.id,
            row_number() over (order by c.embedding <=> query_embedding) as rnk
        from chunks_v2 c
        order by c.embedding <=> query_embedding
        limit candidate_count
    ),
    keyword_scored as (
        select
            c.id,
            upper(query_text) ~ (
                '(^|[^A-Z0-9])' || replace(c.rule_id, '.', '\.') || '($|[^0-9])'
            ) as named,
            ts_rank_cd(c.fts, q.tsq) as text_rank
        from chunks_v2 c, q
        where c.fts @@ q.tsq
           or upper(query_text) ~ (
                '(^|[^A-Z0-9])' || replace(c.rule_id, '.', '\.') || '($|[^0-9])'
           )
    ),
    keyword_hits as (
        select
            k.id,
            k.named,
            row_number() over (order by k.named desc, k.text_rank desc) as rnk
        from keyword_scored k
        order by k.named desc, k.text_rank desc
        limit candidate_count
    ),
    fused as (
        select
            coalesce(v.id, k.id) as id,
            v.rnk::int as vector_rank,
            k.rnk::int as keyword_rank,
            coalesce(k.named, false) as named,
            coalesce(vector_weight / (rrf_k + v.rnk), 0.0)
              + coalesce(keyword_weight / (rrf_k + k.rnk), 0.0) as fused_score
        from vector_hits v
        full outer join keyword_hits k on k.id = v.id
    )
    select
        c.id,
        c.rule_id,
        c.title,
        c.content,
        1 - (c.embedding <=> query_embedding) as similarity,
        f.vector_rank,
        f.keyword_rank,
        f.fused_score::float as fused_score,
        f.named
    from fused f
    join chunks_v2 c on c.id = f.id
    order by f.named desc, f.fused_score desc, similarity desc
    limit match_count;
$$;
