"""Answer a staff member's question from the handbook.

1. Embed the question and run hybrid search (vector + keyword, merged with
   Reciprocal Rank Fusion) to fetch the TOP_K best handbook rules.
2. If the question names real rule IDs (e.g. "What does BI-3.2 say?"), put
   those rules first and treat the question as covered. Otherwise, if even
   the best RAW vector similarity among the matches is below
   SIMILARITY_THRESHOLD, say the handbook doesn't cover it (no model call).
   The fused score is only used for ordering, never for this cut-off.
3. Otherwise add the rules named in those rules' "Related:" lines, remove
   duplicates, and keep at most MAX_CONTEXT_RULES.
4. Ask Claude Haiku to advise the staff member using only those rules, citing
   every rule ID it uses, and escalating to the Centre Manager when the
   handbook doesn't cover the next step.
"""

import re

from rag import clients, config

ESCALATION = " / ".join(config.ESCALATION_RULE_IDS)

SYSTEM_PROMPT = f"""\
You are the Northgate Workspace staff knowledge assistant. The person asking is a \
Northgate staff member (reception, guest relations, or a manager), not a client.

How to answer:
- Advise the staff member on what THEY should do or tell the client: "you should…", \
"don't send it yet", "tell the client…". Never write as if you are the one doing the \
task, and never offer to do it yourself.
- Never tell them to ask reception, "the team" or a colleague in general. If someone \
specific must decide or approve, name the role the handbook names (for example the \
Centre Manager).
- Use ONLY the handbook rules provided. No outside knowledge, no invented steps, \
names, numbers or contacts.
- If the rules don't cover the question or the next step, say plainly that the \
handbook doesn't cover it and tell them to escalate to the Centre Manager \
({ESCALATION}: anything involving money, a contract change, or something they're \
unsure about goes to the Centre Manager, and nothing is promised to the client \
before the Centre Manager decides). Don't fill the gap with your own advice.
- Cite every rule ID you rely on in square brackets right after the point it \
supports, e.g. [RN-1.5]. Cite only rule IDs that appear in the provided rules or \
{ESCALATION}.
- Be short and practical: lead with the answer, then the steps. Plain text or a \
short list; no headings.
"""

NOT_COVERED_ANSWER = (
    "The handbook doesn't cover that. If it's something you need to act on, "
    "don't agree to or promise anything yet: escalate it to the Centre Manager "
    f"[{config.ESCALATION_RULE_IDS[0]}] [{config.ESCALATION_RULE_IDS[1]}]."
)

RULE_ID_PATTERN = re.compile(r"\b[A-Z]{2}-\d+\.\d+\b")
RELATED_LINE = re.compile(r"(?m)^\*\*Related:\*\*(.*)$")


def related_ids(content: str) -> list[str]:
    """Rule IDs listed in a rule's "**Related:**" line, in order."""
    match = RELATED_LINE.search(content)
    return RULE_ID_PATTERN.findall(match.group(1)) if match else []


def gather_rules(matches: list[dict]) -> list[dict]:
    """Top matches first, then their related rules; deduplicated and capped."""
    rules: dict[str, dict] = {}
    for match in matches:
        rules.setdefault(match["rule_id"], match)

    wanted: list[str] = []
    for match in matches:
        for rule_id in related_ids(match["content"]):
            if rule_id not in rules and rule_id not in wanted:
                wanted.append(rule_id)

    room = config.MAX_CONTEXT_RULES - len(rules)
    wanted = wanted[: max(room, 0)]
    if wanted:
        fetched = (
            clients.supabase()
            .table("chunks")
            .select("rule_id, title, content")
            .in_("rule_id", wanted)
            .execute()
            .data
            or []
        )
        by_id = {row["rule_id"]: row for row in fetched}
        # Keep the order the related IDs were listed in; skip any that don't exist.
        for rule_id in wanted:
            if rule_id in by_id:
                rules[rule_id] = {**by_id[rule_id], "similarity": None}

    return list(rules.values())[: config.MAX_CONTEXT_RULES]


def named_rules(question: str) -> list[dict]:
    """Handbook rules whose IDs are written in the question, in order.

    IDs that don't exist in the handbook are ignored.
    """
    ids = list(dict.fromkeys(RULE_ID_PATTERN.findall(question.upper())))
    if not ids:
        return []
    rows = (
        clients.supabase()
        .table("chunks")
        .select("rule_id, title, content")
        .in_("rule_id", ids)
        .execute()
        .data
        or []
    )
    by_id = {row["rule_id"]: {**row, "similarity": None} for row in rows}
    return [by_id[i] for i in ids if i in by_id]


def cited_ids(answer: str, allowed: set[str]) -> list[str]:
    """Rule IDs the answer cites, in first-mention order, limited to real rules."""
    seen: list[str] = []
    for rule_id in RULE_ID_PATTERN.findall(answer):
        if rule_id in allowed and rule_id not in seen:
            seen.append(rule_id)
    return seen


def answer_question(question: str) -> dict:
    """Return a dict describing the answer.

    Keys:
      answer      – the text shown to the staff member
      cited_ids   – rule IDs the answer cites, in order
      sources     – [{rule_id, title}] for each cited rule that was retrieved
      context_ids – every rule ID passed to the model
      similarity  – the best match's similarity score (None if no match)
    """
    query_embedding = clients.embed([question], input_type="query")[0]

    matches = (
        clients.supabase()
        .rpc(
            "hybrid_search",
            {
                "query_text": question,
                "query_embedding": query_embedding,
                "match_count": config.TOP_K,
                "candidate_count": config.HYBRID_CANDIDATES,
                "rrf_k": config.RRF_K,
            },
        )
        .execute()
        .data
        or []
    )
    # Results are ordered by fused score, so the highest raw similarity may not
    # be the first row: take the max.
    best = max((m["similarity"] for m in matches), default=None)

    # A question that names a real rule ID ("What does BI-3.2 say?") is covered
    # by definition, even though a bare ID has almost no meaning for the vector
    # search to match. Those rules go first; every other question keeps the
    # raw-similarity cut-off below.
    named = named_rules(question)
    if named:
        named_ids = {rule["rule_id"] for rule in named}
        matches = named + [m for m in matches if m["rule_id"] not in named_ids]

    # The "not covered" cut-off uses raw vector similarity, not the fused score.
    if not named and (best is None or best < config.SIMILARITY_THRESHOLD):
        return {
            "answer": NOT_COVERED_ANSWER,
            "cited_ids": list(config.ESCALATION_RULE_IDS),
            "sources": [],
            "context_ids": [],
            "similarity": best,
        }

    rules = gather_rules(matches)
    context = "\n\n".join(rule["content"] for rule in rules)
    user_content = (
        f"<handbook_rules>\n{context}\n</handbook_rules>\n\n"
        f"Staff member's question: {question}"
    )

    message = clients.anthropic_client().messages.create(
        model=config.ANSWER_MODEL,
        max_tokens=config.MAX_ANSWER_TOKENS,
        output_config={"effort": config.ANSWER_EFFORT},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}],
    )
    # The response may start with a thinking block, so keep only text blocks.
    answer = "".join(block.text for block in message.content if block.type == "text")

    titles = {rule["rule_id"]: rule["title"] for rule in rules}
    cited = cited_ids(answer, set(titles) | set(config.ESCALATION_RULE_IDS))
    return {
        "answer": answer,
        "cited_ids": cited,
        "sources": [{"rule_id": i, "title": titles[i]} for i in cited if i in titles],
        "context_ids": list(titles),
        "similarity": best,
    }


if __name__ == "__main__":
    import sys

    q = " ".join(sys.argv[1:]) or "When is reception open?"
    result = answer_question(q)
    print(result["answer"])
    print(f"\n[cited: {', '.join(result['cited_ids']) or 'none'}]")
    print(f"[context: {', '.join(result['context_ids']) or 'none'}]")
    if result["similarity"] is not None:
        print(f"[best match similarity: {result['similarity']:.3f}]")
