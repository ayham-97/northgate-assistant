-- Northgate Assistant — migration 003: usage limits and question log
-- Paste this into the Supabase SQL editor and run it, AFTER 002_hybrid_search.sql.
-- Safe to re-run: every statement uses IF NOT EXISTS / OR REPLACE.
--
-- One row per question a visitor asks in the live app. The rows are both the
-- counter for the "per hour / per day across all visitors" limits and the
-- question log the visitor notice mentions. The eval script does not write here.

-- 1. The table.
create table if not exists question_log (
    id          bigint generated always as identity primary key,
    created_at  timestamptz not null default now(),
    session_id  text,
    question    text not null,
    behaviour   text,     -- "answer" / "route" / "not_covered" / "error", filled in after answering
    cited_ids   text[]
);

create index if not exists question_log_created_at_idx on question_log (created_at);

-- 2. Row Level Security on, with NO policies: the public anon key and logged-in
--    users can't read or write anything. The app uses the service key, which
--    bypasses RLS.
alter table question_log enable row level security;

-- 3. Check the limits and, if there is room, record the question — in one
--    step, so two visitors asking at the same moment can't both take the last
--    slot (the advisory lock makes concurrent calls wait their turn).
--    Windows are rolling: "per hour" = the last 60 minutes, "per day" = the
--    last 24 hours. When a limit is hit, retry_after_seconds says how long until
--    enough old questions drop out of the window for one more to fit.
create or replace function reserve_question(
    p_session_id   text,
    p_question     text,
    p_hourly_limit int,
    p_daily_limit  int
)
returns table (
    allowed              boolean,
    limit_hit            text,    -- null, 'hour' or 'day'
    retry_after_seconds  int,
    log_id               bigint
)
language plpgsql
security invoker
set search_path = public
as $$
declare
    v_count  int;
    v_oldest timestamptz;
    v_id     bigint;
begin
    perform pg_advisory_xact_lock(hashtext('northgate_reserve_question'));

    -- Daily limit (checked first: its wait is the longer one).
    select count(*) into v_count
    from question_log where created_at > now() - interval '1 day';
    if v_count >= p_daily_limit then
        -- The question that has to expire for a slot to open.
        select created_at into v_oldest
        from question_log where created_at > now() - interval '1 day'
        order by created_at
        offset v_count - p_daily_limit limit 1;
        return query select false, 'day'::text,
            greatest(ceil(extract(epoch from v_oldest + interval '1 day' - now()))::int, 1),
            null::bigint;
        return;
    end if;

    -- Hourly limit.
    select count(*) into v_count
    from question_log where created_at > now() - interval '1 hour';
    if v_count >= p_hourly_limit then
        select created_at into v_oldest
        from question_log where created_at > now() - interval '1 hour'
        order by created_at
        offset v_count - p_hourly_limit limit 1;
        return query select false, 'hour'::text,
            greatest(ceil(extract(epoch from v_oldest + interval '1 hour' - now()))::int, 1),
            null::bigint;
        return;
    end if;

    insert into question_log (session_id, question)
    values (p_session_id, p_question)
    returning id into v_id;

    return query select true, null::text, 0, v_id;
end;
$$;

-- 4. Only the server (service role) may call it.
revoke all on function reserve_question(text, text, int, int) from public, anon, authenticated;
grant execute on function reserve_question(text, text, int, int) to service_role;
