"""Ingest the handbook into Supabase.

Reads every handbook/*.md file, splits it into rules at each "## " heading,
embeds the rules with Voyage in as few requests as the rate limits allow, and
upserts them into the `chunks` table (keyed on rule_id, so re-running updates
rules in place). Rows whose rule_id is no longer in the handbook are deleted,
so retired rules stop being answered.

Run with:  uv run python -m rag.ingest

Experiment option (Phase 6 experiment 5; never touches `chunks`):
    uv run python -m rag.ingest --experiment B   # strip "Applies when", no context
    uv run python -m rag.ingest --experiment C   # strip it, add generated context
writes to config.EXP_CHUNKS_TABLE instead. The "Applies when" line is removed
while parsing (handbook/*.md is not edited). For C, rag.contexts generates (or
reuses) a context per rule; it is stored in the `context` column and prepended
to the embedded text and the keyword index, while `content` (what the answer
step receives) is the rule without "Applies when".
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


def load_rules(strip: bool = False) -> list[dict]:
    """Read and parse every handbook file, sorted by filename.

    strip=True removes the "Applies when" lines first (experiment ingest); each
    rule then also carries its file and the removed line, for the context step.
    """
    rules: list[dict] = []
    for path in sorted(glob.glob(HANDBOOK_GLOB)):
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        if not strip:
            rules.extend(parse_rules(text))
            continue
        originals = {r["rule_id"]: r["content"] for r in parse_rules(text)}
        for rule in parse_rules(strip_applies_when(text)):
            found = APPLIES_WHEN.search(originals[rule["rule_id"]])
            rule["file"] = path
            rule["applies_when"] = found.group(0).strip() if found else None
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
    parser.add_argument("--experiment", choices=["B", "C"],
                        help="experiment 5: write to the experiment table instead of chunks")
    parser.add_argument("--regenerate", default="",
                        help="with --experiment C: comma-separated rule IDs whose context "
                             "is written again even if the rule didn't change")
    args = parser.parse_args()
    table = config.EXP_CHUNKS_TABLE if args.experiment else "chunks"

    rules = load_rules(strip=bool(args.experiment))
    if not rules:
        # Stop here rather than deleting every row from the table. Exit with an
        # error so an automated (GitHub Actions) run shows as failed.
        raise SystemExit(f"No rules found in {HANDBOOK_GLOB}. Nothing ingested.")

    ids = [rule["rule_id"] for rule in rules]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        raise SystemExit(f"Duplicate rule IDs in the handbook: {', '.join(duplicates)}")

    contexts: dict[str, str] = {}
    if args.experiment:
        missing = [r["rule_id"] for r in rules if r["applies_when"] is None]
        print(f"Experiment {args.experiment}: stripped \"Applies when\" from "
              f"{len(rules) - len(missing)} rule(s)" + (f" (none in {', '.join(missing)})" if missing else ""))
    if args.experiment == "C":
        from rag import contexts as ctx

        file_texts = {}
        for path in sorted({r["file"] for r in rules}):
            with open(path, encoding="utf-8") as handle:
                file_texts[path] = strip_applies_when(handle.read())
        regenerate = {r.strip() for r in args.regenerate.split(",") if r.strip()}
        unknown = regenerate - set(ids)
        if unknown:
            raise SystemExit(f"--regenerate: unknown rule ID(s): {', '.join(sorted(unknown))}")
        contexts, stats = ctx.contexts_for(rules, file_texts, regenerate)
        for rule_id, before, after in stats["changes"]:
            print(f"Context {rule_id}:\n  before: {before}\n  after:  {after}")
        print(
            f"Contexts: {stats['generated']} generated, {stats['reused']} reused "
            f"({config.CONTEXTS_FILE}). Tokens: {stats['input_tokens']} input, "
            f"{stats['cache_write_tokens']} cache write, {stats['cache_read_tokens']} cache read, "
            f"{stats['output_tokens']} output. Cost ${stats['cost_usd']:.5f}"
        )

    def embed_text(rule: dict) -> str:
        context = contexts.get(rule["rule_id"])
        return f"{context}\n\n{rule['content']}" if context else rule["content"]

    # Embed all rule bodies (input_type="document" for stored text).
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
            **({"context": contexts.get(rule["rule_id"])} if args.experiment else {}),
        }
        for rule, embedding in zip(rules, embeddings, strict=True)
    ]

    db = clients.supabase()
    db.table(table).upsert(rows, on_conflict="rule_id").execute()

    # Remove retired rules: anything in the table that the handbook no longer has.
    existing = db.table(table).select("rule_id").execute().data or []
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
