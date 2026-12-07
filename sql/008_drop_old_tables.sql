-- Northgate Assistant — migration 008: drop the pre-switch tables and search functions.
-- Run once in the Supabase SQL editor, after Phase 8 (the final test-set run, 2026-12-07).
-- The live app uses only chunks_v2 + hybrid_search_v4 (rag/config.py). After this runs,
-- the rollback to `chunks` + `hybrid_search_v2` described in docs/decisions.md is gone.
-- No CASCADE: if anything unexpected still depends on these, the drop fails and the
-- whole transaction is rolled back.

begin;

-- Safety check: stop if the live table is missing or empty.
do $$
begin
    if (select count(*) from chunks_v2) = 0 then
        raise exception 'chunks_v2 is empty: not dropping anything';
    end if;
end $$;

-- Search functions first (they read the tables below).
drop function if exists hybrid_search(text, vector, int, int, int);
drop function if exists hybrid_search_v2(text, vector, int, int, int, float, float);
drop function if exists hybrid_search_v3(text, vector, int, int, int, float, float);
drop function if exists match_chunks(vector, int);   -- original Day 1 search over `chunks`, unused

-- Then the tables (their indexes go with them).
drop table if exists chunks_exp;
drop table if exists chunks;

commit;

-- Check afterwards: should list only chunks_v2 / question_log and hybrid_search_v4 / reserve_question.
select table_name from information_schema.tables
where table_schema = 'public' order by 1;
select routine_name from information_schema.routines
where routine_schema = 'public' order by 1;
