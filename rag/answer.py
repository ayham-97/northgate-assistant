"""Answer a staff member's question from the handbook.

0. If this is a follow-up in a chat, rewrite it into a standalone question with
   Claude Haiku (skipped on a chat's first question; if the rewrite fails or
   takes longer than REWRITE_TIMEOUT_SECONDS, the original question is used).
1. Embed the question and run hybrid search (vector + keyword, merged with
   Reciprocal Rank Fusion) to fetch the TOP_K best handbook rules.
2. If the question names real rule IDs (e.g. "What does BI-3.2 say?"), put
   those rules first and treat the question as covered. Otherwise, if even
   the best RAW vector similarity among the matches is below
   SIMILARITY_THRESHOLD, return behaviour "not_covered" (no model call).
   The fused score is only used for ordering, never for this cut-off.
3. Otherwise add the rules named in those rules' "Related:" lines, remove
   duplicates, and keep at most MAX_CONTEXT_RULES.
4. Ask Claude Haiku to advise the staff member using only those rules, citing
   every rule ID it uses. Its reply is structured: a behaviour ("answer",
   "route" or "not_covered") plus the answer text. So "not_covered" has two
   sources: the similarity cut-off (no model call) and the model deciding the
   retrieved rules don't actually answer the question.

The result is an AnswerResult with three main fields: behaviour ("answer",
"route" or "not_covered"), answer (the text) and cited_ids.
"""

import concurrent.futures
import re
from dataclasses import dataclass, field
from typing import Literal

from pydantic import BaseModel, Field

from rag import clients, config

Behaviour = Literal["answer", "route", "not_covered"]


@dataclass
class AnswerResult:
    """What the assistant returns for one question."""

    behaviour: Behaviour  # "answer", "route" or "not_covered"
    answer: str  # the text shown to the staff member
    cited_ids: list[str]  # rule IDs the answer cites, in order
    # Extra detail for the app and the eval script.
    sources: list[dict] = field(default_factory=list)  # [{rule_id, title}]
    context_ids: list[str] = field(default_factory=list)  # rules given to the model
    similarity: float | None = None  # best raw vector similarity
    search_query: str = ""  # the question actually searched (after any rewrite)


class ModelReply(BaseModel):
    """The structured reply the answer model must return."""

    behaviour: Behaviour = Field(
        description=(
            '"not_covered" if the provided rules don\'t answer the question; '
            '"route" if the bottom line is that the staff member can\'t do or '
            "agree to what they asked without someone else's decision; "
            'otherwise "answer". Must match what the answer text says.'
        )
    )
    answer: str = Field(description="The advice for the staff member, with rule IDs cited.")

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

Choosing the behaviour (pick exactly one):
- "not_covered" when the provided rules don't actually answer the question: they \
may be on a nearby topic, but none of them says anything about what was asked. \
Say plainly that the handbook doesn't cover it and tell them to escalate to the \
Centre Manager ({ESCALATION}). Don't stretch a loosely related rule into an answer.
- "route" when the staff member asks whether THEY can do, allow or agree to \
something, and that is someone else's decision: the governing rule names an \
approval role (its **Approval:** line is not "None"), the request is an exception \
to what the rules allow, or the handbook says to escalate the situation. Tell them \
they can't decide it themselves, who decides, and what to tell the client meanwhile.
- "answer" for facts, prices, hours, and explaining how a process works, \
including a process that has an approval or sign-off step done by someone else: \
describe that step as one of the steps. Steps the staff member can carry out \
themselves are "answer" too.

The behaviour must match what your answer text says:
- If the answer says the handbook doesn't cover the question, the behaviour is \
"not_covered".
- If the bottom line of the answer is that the staff member must escalate, or \
get someone's approval or decision before they can do what they asked, the \
behaviour is "route". An approval step listed inside a process you are explaining \
does not make it "route".
- Otherwise the behaviour is "answer".
"""

REWRITE_PROMPT = """\
You rewrite a staff member's latest message in a chat about the Northgate Workspace \
staff handbook into ONE standalone question that can be understood without the chat. \
Use the earlier turns only to fill in what the latest message leaves out (e.g. \
"and the deposit?" after a question about late fees becomes "What is the security \
deposit?"). If the latest message already stands on its own, return it unchanged. \
Do not answer it. Reply with the question only.\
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


# One background thread for rewrites, so a slow rewrite can be abandoned after
# REWRITE_TIMEOUT_SECONDS without blocking the answer.
_rewrite_pool = concurrent.futures.ThreadPoolExecutor(max_workers=2)


def _call_rewrite(question: str, history: list[dict]) -> str:
    transcript = "\n\n".join(
        f"Staff member: {turn['question']}\nAssistant: {turn['answer']}"
        for turn in history
    )
    message = (
        clients.anthropic_client()
        .with_options(timeout=config.REWRITE_TIMEOUT_SECONDS, max_retries=0)
        .messages.create(
            model=config.REWRITE_MODEL,
            max_tokens=config.REWRITE_MAX_TOKENS,
            # A short, mechanical task: no thinking, for speed.
            thinking={"type": "disabled"},
            output_config={"effort": "low"},
            system=REWRITE_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"<earlier_turns>\n{transcript}\n</earlier_turns>\n\n"
                        f"Latest message: {question}"
                    ),
                }
            ],
        )
    )
    text = "".join(b.text for b in message.content if b.type == "text").strip()
    if not text:
        raise ValueError("empty rewrite")
    return text


def standalone_question(question: str, history: list[dict] | None) -> str:
    """Turn a follow-up into a standalone question, using the last few turns.

    history is a list of {"question", "answer"} dicts, oldest first. With no
    history (the first question of a chat) the question is returned as is. If
    the rewrite fails or takes too long, the original question is returned.
    """
    turns = (history or [])[-config.HISTORY_TURNS :]
    if not turns:
        return question
    future = _rewrite_pool.submit(_call_rewrite, question, turns)
    try:
        return future.result(timeout=config.REWRITE_TIMEOUT_SECONDS)
    except Exception:  # timeout or any API/parse error: fall back
        return question


def answer_question(question: str, history: list[dict] | None = None) -> AnswerResult:
    """Answer a question, optionally as a follow-up in a chat.

    history: earlier turns of this chat as {"question", "answer"} dicts, oldest
    first. Only the last HISTORY_TURNS are used.
    """
    question = standalone_question(question, history)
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
        return AnswerResult(
            behaviour="not_covered",
            answer=NOT_COVERED_ANSWER,
            cited_ids=list(config.ESCALATION_RULE_IDS),
            similarity=best,
            search_query=question,
        )

    rules = gather_rules(matches)
    context = "\n\n".join(rule["content"] for rule in rules)
    user_content = (
        f"<handbook_rules>\n{context}\n</handbook_rules>\n\n"
        f"Staff member's question: {question}"
    )

    message = clients.anthropic_client().messages.parse(
        model=config.ANSWER_MODEL,
        max_tokens=config.MAX_ANSWER_TOKENS,
        output_config={"effort": config.ANSWER_EFFORT},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}],
        output_format=ModelReply,
    )
    reply = message.parsed_output
    if reply is None:
        # Shouldn't happen with structured outputs; if it does, show the raw
        # text and treat it as a plain answer.
        text = "".join(b.text for b in message.content if b.type == "text")
        reply = ModelReply(behaviour="answer", answer=text)

    titles = {rule["rule_id"]: rule["title"] for rule in rules}
    cited = cited_ids(reply.answer, set(titles) | set(config.ESCALATION_RULE_IDS))
    return AnswerResult(
        behaviour=reply.behaviour,
        answer=reply.answer,
        cited_ids=cited,
        sources=[{"rule_id": i, "title": titles[i]} for i in cited if i in titles],
        context_ids=list(titles),
        similarity=best,
        search_query=question,
    )


if __name__ == "__main__":
    import sys

    # Each argument is one question; later ones are asked as follow-ups.
    questions = sys.argv[1:] or ["When is reception open?"]
    history: list[dict] = []
    for q in questions:
        result = answer_question(q, history)
        print(f"=== {q}")
        if result.search_query != q:
            print(f"[searched as: {result.search_query}]")
        print(result.answer)
        print(f"\n[behaviour: {result.behaviour}]")
        print(f"[cited: {', '.join(result.cited_ids) or 'none'}]")
        print(f"[context: {', '.join(result.context_ids) or 'none'}]")
        if result.similarity is not None:
            print(f"[best match similarity: {result.similarity:.3f}]")
        print()
        history.append({"question": q, "answer": result.answer})
