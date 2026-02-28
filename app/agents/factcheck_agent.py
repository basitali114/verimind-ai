from typing import TypedDict


class FactCheckResult(TypedDict):
    factual_score: int
    matched_claims: int
    total_claims: int


def run(answer: str, sources: list[str]) -> FactCheckResult:
    """
    FactCheck Agent: measures how much the answer text overlaps
    with retrieved source documents using keyword matching.
    """
    if not sources or not answer:
        return {"factual_score": 0, "matched_claims": 0, "total_claims": 0}

    answer_lower = answer.lower()
    # Split sources into individual sentences as "claims"
    claims = []
    for source in sources:
        claims.extend([s.strip() for s in source.split(".") if len(s.strip()) > 20])

    matched = 0
    for claim in claims:
        # Check if at least 3 significant words from claim appear in answer
        words = [w for w in claim.lower().split() if len(w) > 4]
        if len(words) == 0:
            continue
        matches = sum(1 for w in words if w in answer_lower)
        if matches >= min(3, len(words)):
            matched += 1

    total = max(len(claims), 1)
    score = int((matched / total) * 100)

    return {
        "factual_score": min(100, score),
        "matched_claims": matched,
        "total_claims": total,
    }
