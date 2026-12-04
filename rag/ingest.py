"""Ingest the handbook into Supabase.

Reads every handbook/*.md file, splits it into rules at each "## " heading,
embeds each rule with Voyage, and upserts the results into the `chunks` table
(keyed on rule_id, so re-running updates rules in place).

Run with:  uv run python -m rag.ingest
"""

import glob
import re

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


def main() -> None:
    rules = load_rules()
    if not rules:
        print(f"No rules found in {HANDBOOK_GLOB}. Nothing to ingest.")
        return

    # Embed all rule bodies in one batch (input_type="document" for stored text).
    embeddings = clients.voyage().embed(
        [rule["content"] for rule in rules],
        model=config.EMBEDDING_MODEL,
        input_type="document",
    ).embeddings

    rows = [
        {
            "rule_id": rule["rule_id"],
            "title": rule["title"],
            "content": rule["content"],
            "embedding": embedding,
        }
        for rule, embedding in zip(rules, embeddings)
    ]

    clients.supabase().table("chunks").upsert(rows, on_conflict="rule_id").execute()

    ids = ", ".join(row["rule_id"] for row in rows)
    print(f"Ingested {len(rows)} rule(s): {ids}")


if __name__ == "__main__":
    main()
