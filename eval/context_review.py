"""Write docs/context_review.md: every rule with its text, the removed
"Applies when" line and its generated context, plus the review flags.

Usage: uv run python eval/context_review.py

REVIEW holds the reviewer's verdict per rule (only flagged or noted rules are
listed; every other rule was read and found accurate). REGENERATED records
contexts that were rewritten after the review, with the earlier text.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rag import config, ingest  # noqa: E402

# Criterion: flag any context that states where something goes, who handles it,
# or a condition that isn't explicitly in its own rule.
REVIEW = {
    "FA-1.1": ("FLAG", "Routing error: joins IT faults and washroom problems in one clause "
               "\"which go to building management\". The rule sends IT problems to the IT "
               "Officer (CO-5.3); only washrooms go to building management."),
    "AP-1.2": ("FLAG", "Scope error: \"booking the building on a public holiday\". The rule "
               "(MR-1.5) covers meeting room and event bookings on public holidays, not the "
               "building."),
    "MR-1.4": ("NOTE", "Not flagged: asks \"whether they can switch a session to another day\" "
               "for any booking, while the rule only mentions moving sessions for long-term "
               "bookings (same calendar month). It is phrased as a question, not a statement, "
               "and the old \"Applies when\" line also said \"cancel or move a booking\"."),
}

REGENERATED = {
    "FA-1.1": "A member reports a broken chair, a light out in their office, a door that "
              "won't close, or a room that's too hot or cold, and staff ask who to tell or "
              "what to do next. It also covers IT faults raised by members and washroom "
              "problems, which go to building management instead.",
    "AP-1.2": "Staff are asked whether a client can get a renewal price or increase, "
              "flexible terms to keep them from leaving, or a lower early-exit amount. Other "
              "questions cover ending a lease for non-payment, sending a final notice, moving "
              "an onboarding client to another staff member, event quotes, staying late for "
              "an event, booking the building on a public holiday, or requesting a lease "
              "longer than one year.",
}


def main() -> int:
    store = json.loads(Path(ROOT / config.CONTEXTS_FILE).read_text(encoding="utf-8"))
    rules = ingest.load_rules(strip=True)
    flags = [r for r, (kind, _) in REVIEW.items() if kind == "FLAG"]
    lines = [
        "# Generated context review (Experiment 5, version C)", "",
        f"All {len(rules)} rules: the rule text (as the answer step receives it, without "
        "\"Applies when\"), the hand-written \"Applies when\" line it replaces, and the "
        "context Claude Haiku generated (`rag/contexts.py`, stored in "
        f"`{config.CONTEXTS_FILE}`).", "",
        "**Review criterion:** flag any context that states where something goes, who "
        "handles it, or a condition that isn't explicitly in its own rule. Every context "
        "was read against its rule; an automated check also listed every role or place "
        "named in a context but not in its rule (it found only staff named as the person "
        "asking, e.g. \"a receptionist is asked…\", none as a destination).", "",
        f"**Result:** {len(flags)} flagged ({', '.join(flags)}), regenerated after the "
        "prompt was tightened in general terms (see below); 1 noted, not flagged (MR-1.4). "
        "All other contexts: no routing, responsibility or condition beyond the rule.", "",
        "## Regenerated contexts", "",
        "Prompt change (general, applies to every future context): only restate routing "
        "(who handles something, where it goes, who to contact) and conditions that appear "
        "in the rule itself, and leave routing out when unsure; never combine cases the "
        "rule treats differently into one clause or list with a shared destination or "
        "condition; keep the rule's own scope (a room booking is not a booking of the "
        "building). Only the flagged rules were regenerated "
        "(`rag.ingest --experiment C --regenerate FA-1.1,AP-1.2`); the other 74 keep the "
        "context they were reviewed with.", "",
        "| Rule | Before | After |", "|---|---|---|",
    ]
    for rule_id, before in REGENERATED.items():
        lines.append(f"| {rule_id} | {before} | {store[rule_id]['context']} |")
    lines += ["", "## All rules", ""]
    for rule in rules:
        rule_id = rule["rule_id"]
        entry = store[rule_id]
        body = "\n".join(
            line for line in rule["content"].splitlines()[1:]
            if not line.startswith("**Effective")
        )
        verdict = REVIEW.get(rule_id)
        status = "OK" if verdict is None else verdict[0]
        if rule_id in REGENERATED:
            status += " → regenerated"
        lines += [
            f"### {rule_id} {rule['title']} — {status}", "",
            "Rule text:", "",
            *[f"> {line}" if line else ">" for line in body.splitlines()], "",
            f"- **Old \"Applies when\":** {(rule['applies_when'] or '—').replace('**Applies when:** ', '')}",
            f"- **Generated context:** {entry['context']}",
        ]
        if rule_id in REGENERATED:
            lines.append(f"- **Before regeneration:** {REGENERATED[rule_id]}")
        if verdict:
            lines.append(f"- **Review:** {verdict[1]}")
        lines.append("")
    out = ROOT / "docs" / "context_review.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)} ({len(rules)} rules, {len(flags)} flagged)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
