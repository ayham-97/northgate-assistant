"""Ingest the handbook into Supabase.

Reads every handbook/*.md file, splits it into rules at each "## " heading,
embeds the rules with Voyage in as few requests as the rate limits allow, and
upserts them into the `chunks` table (keyed on rule_id, so re-running updates
rules in place). Rows whose rule_id is no longer in the handbook are deleted,
so retired rules stop being answered.

Run with:  uv run python -m rag.ingest
"""

import glob
import re
import time

from rag import clients, config

HANDBOOK_GLOB = "handbook/*.md"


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
    """Read and parse every handbook file, sorted by filename."""
    rules: list[dict] = []
    for path in sorted(glob.glob(HANDBOOK_GLOB)):
        with open(path, encoding="utf-8") as handle:
            rules.extend(parse_rules(handle.read()))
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
    rules = load_rules()
    if not rules:
        # Stop here rather than deleting every row from the table. Exit with an
        # error so an automated (GitHub Actions) run shows as failed.
        raise SystemExit(f"No rules found in {HANDBOOK_GLOB}. Nothing ingested.")

    ids = [rule["rule_id"] for rule in rules]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        raise SystemExit(f"Duplicate rule IDs in the handbook: {', '.join(duplicates)}")

    # Embed all rule bodies (input_type="document" for stored text).
    batches = batch_texts([rule["content"] for rule in rules])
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
        }
        for rule, embedding in zip(rules, embeddings, strict=True)
    ]

    db = clients.supabase()
    db.table("chunks").upsert(rows, on_conflict="rule_id").execute()

    # Remove retired rules: anything in the table that the handbook no longer has.
    existing = db.table("chunks").select("rule_id").execute().data or []
    stale = sorted({row["rule_id"] for row in existing} - set(ids))
    if stale:
        db.table("chunks").delete().in_("rule_id", stale).execute()

    print(
        f"Ingested {len(rows)} rule(s) in {len(batches)} Voyage request(s). "
        f"Deleted {len(stale)} retired rule(s)"
        + (f": {', '.join(stale)}" if stale else ".")
    )


if __name__ == "__main__":
    main()
