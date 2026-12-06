-- Northgate Assistant — migration 005: hybrid_search_v2 (weighted RRF).
-- Phase 6 experiment 2 (branch exp/weighted-fusion). Identical to hybrid_search
-- in 002 (same any-word keyword query, same exact rule-ID match ranked first,
-- same raw-cosine `similarity`), plus two weights:
--   fused_score = vector_weight / (rrf_k + vector_rank)
--               + keyword_weight / (rrf_k + keyword_rank)
-- A rule whose ID is named in the question (e.g. "Explain RN-1.5") is always
-- returned first, whatever the weights: the `named` flag is carried through to
-- the result and ordered on first. It comes from the keyword search, so a named
-- rule is returned even when it isn't in the vector top candidate_count.
-- With both weights at 1.0 the order matches hybrid_search, except that a named
-- rule is now guaranteed 1st (in hybrid_search it was only 1st in the keyword list).
-- hybrid_search itself is left unchanged, because the live app on main calls it.
-- Safe to re-run: the old version is dropped first, because the return
-- columns changed (create or replace can't change them).

drop function if exists hybrid_search_v2(text, vector, int, int, int, float, float);

create or replace function hybrid_search_v2(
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
        from chunks c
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
        from chunks c, q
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
    join chunks c on c.id = f.id
    order by f.named desc, f.fused_score desc, similarity desc
    limit match_count;
$$;
