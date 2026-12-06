"""Generated retrieval context for handbook rules (Phase 6 experiment 5, version C).

For each rule, Claude Haiku writes 1–2 sentences on which situations and staff
questions the rule covers, in plain staff language. The context is prepended to
the text that is embedded and keyword-indexed; the answer step never sees it.

Haiku gets the whole handbook file the rule belongs to (with the "Applies when"
lines removed, like the rules themselves) as a cached system block, then the
rule. Rules are processed file by file, so every rule after the first in a file
reads the file from the prompt cache.

Generated contexts are stored in config.CONTEXTS_FILE, keyed by rule ID with a
hash of the rule text: a re-ingest reuses a stored context unless that rule
changed, or its ID is passed in `regenerate`. Each entry records the prompt
version it was made with, so a prompt change doesn't silently rewrite every
context; regenerate the ones that need it. The file is meant to be read by a
person.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from rag import clients, config

CONTEXT_SYSTEM = """\
You write short retrieval context for rules in the staff handbook of Northgate \
Workspace, a coworking and business centre. A search system will use your text \
to match staff questions to the right rule.

Below is the full handbook section the rule comes from, for background only. \
The rule itself follows in the user message.

For that rule, write 1–2 sentences describing which situations and staff \
questions it covers, in the plain words a receptionist or community manager \
would use when asking (for example "a client wants…", "someone asks whether…"). \
Mention the kinds of requests, people and situations involved, not the rule's \
answer in detail.

Use only what the rule and the section say. Don't invent facts, numbers, names, \
places or exceptions that aren't there, and don't describe situations another \
rule in the section covers instead.

Accuracy rules:
- Only restate routing (who handles something, where it goes, who to contact) \
and conditions that appear in this rule itself. If you're unsure, describe the \
situation and leave the routing out.
- When the rule treats cases differently (different people, places or \
conditions), never combine them into one clause or one list that shares a \
single destination or condition.
- Describe what the rule applies to with the rule's own scope: don't widen it \
(e.g. a room booking is not a booking of the building).

Reply with the sentences only: no heading, no rule ID, no quotes, no preamble."""

# Recorded on each stored context (which prompt and model wrote it).
PROMPT_VERSION = hashlib.sha256(
    (CONTEXT_SYSTEM + config.CONTEXT_MODEL).encode("utf-8")
).hexdigest()[:12]


def _key(rule_content: str) -> str:
    return hashlib.sha256(rule_content.encode("utf-8")).hexdigest()[:16]


def _load_store() -> dict:
    path = Path(config.CONTEXTS_FILE)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def _save_store(store: dict) -> None:
    path = Path(config.CONTEXTS_FILE)
    path.parent.mkdir(parents=True, exist_ok=True)
    ordered = dict(sorted(store.items()))
    path.write_text(json.dumps(ordered, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _generate(file_text: str, rule_content: str):
    message = clients.anthropic_client().messages.create(
        model=config.CONTEXT_MODEL,
        max_tokens=config.CONTEXT_MAX_TOKENS,
        output_config={"effort": config.CONTEXT_EFFORT},
        system=[
            {"type": "text", "text": CONTEXT_SYSTEM},
            {
                "type": "text",
                "text": f"<handbook_section>\n{file_text}\n</handbook_section>",
                "cache_control": {"type": "ephemeral"},
            },
        ],
        messages=[{"role": "user", "content": f"<rule>\n{rule_content}\n</rule>"}],
    )
    if message.stop_reason != "end_turn":
        raise RuntimeError(f"context generation stopped: {message.stop_reason}")
    text = " ".join(b.text.strip() for b in message.content if b.type == "text").strip()
    if not text:
        raise RuntimeError("context generation returned no text")
    return text, message.usage


def _cost(usage) -> float:
    price = config.PRICES_PER_MTOK[config.CONTEXT_MODEL]
    cache_write = (usage.cache_creation_input_tokens or 0) * price["input"] * 1.25
    cache_read = (usage.cache_read_input_tokens or 0) * price["input"] * 0.1
    return (usage.input_tokens * price["input"] + cache_write + cache_read
            + usage.output_tokens * price["output"]) / 1e6


def contexts_for(rules: list[dict], file_texts: dict[str, str],
                 regenerate: set[str] | None = None) -> tuple[dict[str, str], dict]:
    """Context per rule ID, generating only missing or changed ones.

    rules: dicts with rule_id, title, content (already without "Applies when")
    and file. regenerate: rule IDs to write again even if unchanged. Returns
    (contexts, stats) where stats has generated/reused counts, the changes made
    (rule_id, previous context or None, new context), token totals and the cost.
    """
    regenerate = regenerate or set()
    store = _load_store()
    stats = {"generated": 0, "reused": 0, "changes": [], "input_tokens": 0, "cache_write_tokens": 0,
             "cache_read_tokens": 0, "output_tokens": 0, "cost_usd": 0.0}
    contexts: dict[str, str] = {}
    for rule in rules:  # in file order, so each file's cache is reused
        key = _key(rule["content"])
        entry = store.get(rule["rule_id"])
        if entry and entry.get("key") == key and rule["rule_id"] not in regenerate:
            contexts[rule["rule_id"]] = entry["context"]
            stats["reused"] += 1
            continue
        text, usage = _generate(file_texts[rule["file"]], rule["content"])
        contexts[rule["rule_id"]] = text
        stats["changes"].append((rule["rule_id"], entry["context"] if entry else None, text))
        store[rule["rule_id"]] = {
            "key": key, "file": rule["file"], "title": rule["title"],
            "context": text, "applies_when_removed": rule.get("applies_when"),
            "model": config.CONTEXT_MODEL, "prompt_version": PROMPT_VERSION,
        }
        stats["generated"] += 1
        stats["input_tokens"] += usage.input_tokens
        stats["cache_write_tokens"] += usage.cache_creation_input_tokens or 0
        stats["cache_read_tokens"] += usage.cache_read_input_tokens or 0
        stats["output_tokens"] += usage.output_tokens
        stats["cost_usd"] += _cost(usage)
        _save_store(store)  # keep what's done if a later call fails

    # Drop contexts of rules that no longer exist.
    current = {r["rule_id"] for r in rules}
    for rule_id in [k for k in store if k not in current]:
        del store[rule_id]
    _save_store(store)
    return contexts, stats
