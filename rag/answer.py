"""Answer a question from the handbook.

Embeds the question, fetches the single closest handbook chunk from Supabase,
and asks Claude Haiku to answer using only that chunk, citing the rule ID.

This is the walking-skeleton version: one question, one chunk, one answer.
"""

from rag import clients, config

SYSTEM_PROMPT = (
    "You are the Northgate Workspace staff knowledge assistant. "
    "Answer the staff member's question using ONLY the handbook rule provided "
    "below. Do not use any outside knowledge. If the rule does not contain the "
    "answer, say you do not have a handbook rule covering that and suggest they "
    "check with reception. Always cite the rule ID (for example CO-1.1) in your "
    "answer."
)


def answer_question(question: str) -> dict:
    """Return a dict with the answer text and the source rule (if any).

    Keys: answer, rule_id, title, similarity. When no chunk clears the
    similarity threshold, rule_id/title/similarity are None.
    """
    # Embed the question (input_type="query" for search queries).
    query_embedding = clients.voyage().embed(
        [question],
        model=config.EMBEDDING_MODEL,
        input_type="query",
    ).embeddings[0]

    # Fetch the closest chunk via the match_chunks SQL function.
    response = clients.supabase().rpc(
        "match_chunks",
        {"query_embedding": query_embedding, "match_count": 1},
    ).execute()

    matches = response.data or []
    top = matches[0] if matches else None

    if top is None or top["similarity"] < config.SIMILARITY_THRESHOLD:
        return {
            "answer": (
                "I don't have a handbook rule that covers that. "
                "Please check with reception."
            ),
            "rule_id": None,
            "title": None,
            "similarity": top["similarity"] if top else None,
        }

    user_content = (
        f"Handbook rule {top['rule_id']} ({top['title']}):\n"
        f"{top['content']}\n\n"
        f"Question: {question}"
    )

    message = clients.anthropic_client().messages.create(
        model=config.ANSWER_MODEL,
        max_tokens=config.MAX_ANSWER_TOKENS,
        output_config={"effort": config.ANSWER_EFFORT},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}],
    )

    return {
        # The response may start with a thinking block, so keep only text blocks.
        "answer": "".join(
            block.text for block in message.content if block.type == "text"
        ),
        "rule_id": top["rule_id"],
        "title": top["title"],
        "similarity": top["similarity"],
    }


if __name__ == "__main__":
    import sys

    q = " ".join(sys.argv[1:]) or "When is reception open?"
    result = answer_question(q)
    print(result["answer"])
    if result["rule_id"]:
        print(f"\n[source: {result['rule_id']} — similarity {result['similarity']:.3f}]")
