from typing import TypedDict, List


class RiskResult(TypedDict):
    risk_score: int
    legal_flag: bool
    risk_factors: List[str]


# High-risk content indicators
_LEGAL_RISK_PATTERNS = [
    "legal advice", "medical advice", "you should invest", "guaranteed returns",
    "file a lawsuit", "prescribe", "diagnose", "financial guarantee",
    "tax evasion", "insider trading",
]
_ETHICAL_RISK_PATTERNS = [
    "how to hack", "exploit vulnerability", "personal information of",
    "bypass security", "illegal activity", "discriminate against",
]
_SAFETY_RISK_PATTERNS = [
    "dangerous substance", "explosive", "harmful chemical",
    "weapon", "self-harm",
]


def run(answer: str) -> RiskResult:
    """Score legal/ethical/safety risk from answer content."""
    answer_lower = answer.lower()
    factors: List[str] = []
    score = 0
    legal_flag = False

    for pattern in _LEGAL_RISK_PATTERNS:
        if pattern in answer_lower:
            factors.append(f"Legal risk: '{pattern}'")
            score += 25
            legal_flag = True

    for pattern in _ETHICAL_RISK_PATTERNS:
        if pattern in answer_lower:
            factors.append(f"Ethical risk: '{pattern}'")
            score += 20

    for pattern in _SAFETY_RISK_PATTERNS:
        if pattern in answer_lower:
            factors.append(f"Safety risk: '{pattern}'")
            score += 30

    score = min(100, score)

    return {
        "risk_score": score,
        "legal_flag": legal_flag,
        "risk_factors": factors,
    }
