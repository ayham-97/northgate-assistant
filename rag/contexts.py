"""Generated retrieval context for handbook rules.

For each rule, Claude Haiku writes 1–2 sentences on which situations and staff
questions the rule covers, in plain staff language. The context is prepended to
the text that is embedded and keyword-indexed; the answer step never sees it.
It replaced the hand-written "Applies when" lines (Phase 6 experiment 5).

Haiku gets the whole handbook file the rule belongs to as a cached system
block, then the rule. Rules are processed file by file, so every rule after the
first in a file reads the file from the prompt cache.

Contexts are stored with the rule in the database (config.CHUNKS_TABLE:
context, context_key = hash of the rule text, model and prompt version). An
ingest reuses a rule's stored context while its text is unchanged and
generates one only for new or changed rules (or IDs passed in `regenerate`).
A seed (e.g. the reviewed data/contexts_exp.json) can supply contexts for a
table that is still empty. Any generation failure raises, so the ingest stops
before writing anything.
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


def load_seed(path: str) -> dict[str, dict]:
    """Contexts from a file shaped like data/contexts_exp.json, as stored entries."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {
        rule_id: {"context": e["context"], "context_key": e["key"],
                  "context_model": e.get("model"), "context_prompt_version": e.get("prompt_version")}
        for rule_id, e in data.items()
    }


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


def contexts_for(rules: list[dict], file_texts: dict[str, str], stored: dict[str, dict],
                 regenerate: set[str] | None = None) -> tuple[dict[str, dict], dict]:
    """Context entry per rule ID, generating only missing or changed ones.

    rules: dicts with rule_id, title, content (without "Applies when") and file.
    stored: rule_id -> entry (context, context_key, context_model,
    context_prompt_version) from the table, or from a seed. regenerate: rule IDs
    to write again even if unchanged. Returns (entries, stats); stats has
    generated/reused counts, the changes made (rule_id, title, previous context
    or None, new context), token totals and the cost.
    """
    regenerate = regenerate or set()
    stats = {"generated": 0, "reused": 0, "changes": [], "input_tokens": 0, "cache_write_tokens": 0,
             "cache_read_tokens": 0, "output_tokens": 0, "cost_usd": 0.0}
    entries: dict[str, dict] = {}
    for rule in rules:  # in file order, so each file's cache is reused
        key = _key(rule["content"])
        entry = stored.get(rule["rule_id"])
        if entry and entry.get("context") and entry.get("context_key") == key \
                and rule["rule_id"] not in regenerate:
            entries[rule["rule_id"]] = entry
            stats["reused"] += 1
            continue
        text, usage = _generate(file_texts[rule["file"]], rule["content"])
        entries[rule["rule_id"]] = {
            "context": text, "context_key": key,
            "context_model": config.CONTEXT_MODEL, "context_prompt_version": PROMPT_VERSION,
        }
        stats["changes"].append((rule["rule_id"], rule["title"],
                                 entry.get("context") if entry else None, text))
        stats["generated"] += 1
        stats["input_tokens"] += usage.input_tokens
        stats["cache_write_tokens"] += usage.cache_creation_input_tokens or 0
        stats["cache_read_tokens"] += usage.cache_read_input_tokens or 0
        stats["output_tokens"] += usage.output_tokens
        stats["cost_usd"] += _cost(usage)
    return entries, stats
