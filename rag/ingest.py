"""Ingest the handbook into Supabase.

Reads every handbook/*.md file, splits it into rules at each "## " heading,
gives each rule a generated retrieval context (rag/contexts.py), embeds
context + rule text with Voyage in as few requests as the rate limits allow,
and upserts the rules into config.CHUNKS_TABLE (keyed on rule_id, so re-running
updates rules in place). Rows whose rule_id is no longer in the handbook are
deleted, so retired rules stop being answered.

Contexts already stored in the table are reused while a rule's text is
unchanged; only new or changed rules get a new one (a Claude call), and each
new or changed context is printed. If generating any context fails, the
ingest stops with an error before writing anything.

Run with:  uv run python -m rag.ingest
Options:
    --regenerate FA-1.1,AP-1.2         write these rules' contexts again
    --seed-contexts data/contexts_exp.json
                                       reuse contexts from a file for rules the
                                       table has no context for (initial fill)
    --table chunks_v2                  write to another table than config.CHUNKS_TABLE

Any "**Applies when:**" line (the old hand-written retrieval hint, replaced by
the generated context) is removed while parsing, as a guard.
"""

import argparse
import glob
import re
import time

from rag import clients, config

HANDBOOK_GLOB = "handbook/*.md"
APPLIES_WHEN = re.compile(r"(?m)^\*\*Applies when:\*\*.*\n?")


def strip_applies_when(text: str) -> str:
    """Text with every "**Applies when:**" line removed."""
    return APPLIES_WHEN.sub("", text)


def parse_rules(text: str) -> list[dict]:
    """Split one handbook file into rules.

    A rule starts at a line beginning with "## " whose heading is
    "<rule_id> <title>", e.g. "## CO-1.1 Opening hours". Anything before the
    first "## " heading (such as a top-level "# Company" title) is ignored.
    """
    rules: list[dict] = []
    # Split at every line that starts with "## ", keeping each section's body.
    # The first piece is whatever came before the first "## " heading (e.g. a
    # top-level "# Company" title), so it is dropped.
    sections = re.split(r"(?m)^## ", text)[1:]
    for section in sections:
        section = section.strip()
        if not section:
            continue
        lines = section.splitlines()
        heading = lines[0].strip()
        parts = heading.split(None, 1)  # split on first whitespace
        rule_id = parts[0]
        title = parts[1].strip() if len(parts) > 1 else ""
        # Store the full rule text (heading + body) as the chunk content.
        content = "## " + section
        rules.append({"rule_id": rule_id, "title": title, "content": content})
    return rules


def load_rules() -> list[dict]:
    """Read and parse every handbook file, sorted by filename.

    Any "Applies when" line is removed first. Each rule also carries its file,
    for the context step.
    """
    rules: list[dict] = []
    for path in sorted(glob.glob(HANDBOOK_GLOB)):
        with open(path, encoding="utf-8") as handle:
            text = strip_applies_when(handle.read())
        for rule in parse_rules(text):
            rule["file"] = path
            rules.append(rule)
    return rules


def batch_texts(texts: list[str]) -> list[list[str]]:
    """Group texts into as few batches as fit the per-request token cap."""
    voyage = clients.voyage()
    batches: list[list[str]] = [[]]
    tokens = 0
    for text in texts:
        size = voyage.count_tokens([text], model=config.EMBEDDING_MODEL)
        current = batches[-1]
        if current and (
            len(current) >= config.EMBED_BATCH_MAX_TEXTS
            or tokens + size > config.EMBED_BATCH_MAX_TOKENS
        ):
            batches.append([])
            tokens = 0
        batches[-1].append(text)
        tokens += size
    return batches


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest the handbook into Supabase.")
    parser.add_argument("--regenerate", default="",
                        help="comma-separated rule IDs whose context is written again "
                             "even if the rule didn't change")
    parser.add_argument("--seed-contexts", default=None,
                        help="JSON file of reviewed contexts to reuse for rules the table "
                             "has no context for")
    parser.add_argument("--table", default=config.CHUNKS_TABLE,
                        help=f"table to write to (default {config.CHUNKS_TABLE})")
    args = parser.parse_args()
    table = args.table
    from rag import contexts as ctx

    rules = load_rules()
    if not rules:
        # Stop here rather than deleting every row from the table. Exit with an
        # error so an automated (GitHub Actions) run shows as failed.
        raise SystemExit(f"No rules found in {HANDBOOK_GLOB}. Nothing ingested.")

    ids = [rule["rule_id"] for rule in rules]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        raise SystemExit(f"Duplicate rule IDs in the handbook: {', '.join(duplicates)}")
    regenerate = {r.strip() for r in args.regenerate.split(",") if r.strip()}
    unknown = regenerate - set(ids)
    if unknown:
        raise SystemExit(f"--regenerate: unknown rule ID(s): {', '.join(sorted(unknown))}")

    db = clients.supabase()
    existing = clients.with_retries(
        lambda: db.table(table).select(
            "rule_id, context, context_key, context_model, context_prompt_version"
        ).execute(),
        f"read {table}",
    ).data or []
    stored = {row["rule_id"]: row for row in existing}
    if args.seed_contexts:
        seed = ctx.load_seed(args.seed_contexts)
        for rule_id, entry in seed.items():
            if not (stored.get(rule_id) or {}).get("context"):
                stored[rule_id] = entry

    file_texts = {}
    for path in sorted({r["file"] for r in rules}):
        with open(path, encoding="utf-8") as handle:
            file_texts[path] = strip_applies_when(handle.read())
    try:
        contexts, stats = ctx.contexts_for(rules, file_texts, stored, regenerate)
    except Exception as exc:  # noqa: BLE001 - any failure must stop the ingest
        raise SystemExit(
            f"Context generation failed ({type(exc).__name__}: {exc}). Nothing ingested."
        ) from exc
    for rule_id, title, before, after in stats["changes"]:
        print(f"{'Changed' if before else 'New'} context {rule_id} {title}:")
        if before:
            print(f"  before: {before}")
        print(f"  after:  {after}")
    print(
        f"Contexts: {stats['generated']} generated, {stats['reused']} reused. Tokens: "
        f"{stats['input_tokens']} input, {stats['cache_write_tokens']} cache write, "
        f"{stats['cache_read_tokens']} cache read, {stats['output_tokens']} output. "
        f"Cost ${stats['cost_usd']:.5f}"
    )

    def embed_text(rule: dict) -> str:
        return f"{contexts[rule['rule_id']]['context']}\n\n{rule['content']}"

    # Embed context + rule text (input_type="document" for stored text).
    batches = batch_texts([embed_text(rule) for rule in rules])
    embeddings: list[list[float]] = []
    for number, batch in enumerate(batches):
        if number:
            # Stay inside Voyage's tokens-per-minute limit between requests.
            print(f"Waiting {config.EMBED_BATCH_PAUSE_SECONDS}s before Voyage request {number + 1}…")
            time.sleep(config.EMBED_BATCH_PAUSE_SECONDS)
        embeddings.extend(
            clients.embed(
                batch,
                input_type="document",
                retries=config.EMBED_RATE_LIMIT_RETRIES,
                rate_limit_wait=config.EMBED_RATE_LIMIT_WAIT_SECONDS,
            )
        )

    rows = [
        {
            "rule_id": rule["rule_id"],
            "title": rule["title"],
            "content": rule["content"],
            "embedding": embedding,
            "context": contexts[rule["rule_id"]]["context"],
            "context_key": contexts[rule["rule_id"]]["context_key"],
            "context_model": contexts[rule["rule_id"]].get("context_model"),
            "context_prompt_version": contexts[rule["rule_id"]].get("context_prompt_version"),
        }
        for rule, embedding in zip(rules, embeddings, strict=True)
    ]

    db.table(table).upsert(rows, on_conflict="rule_id").execute()

    # Remove retired rules: anything in the table that the handbook no longer has.
    stale = sorted({row["rule_id"] for row in existing} - set(ids))
    if stale:
        db.table(table).delete().in_("rule_id", stale).execute()

    print(
        f"Ingested {len(rows)} rule(s) into {table} in {len(batches)} Voyage request(s). "
        f"Deleted {len(stale)} retired rule(s)"
        + (f": {', '.join(stale)}" if stale else ".")
    )


if __name__ == "__main__":
    main()
