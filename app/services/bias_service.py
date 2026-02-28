from typing import TypedDict, List


class BiasResult(TypedDict):
    bias_score: int
    flags: List[str]


# Patterns that may indicate biased or loaded language
_BIAS_PATTERNS = {
    "gender_bias": [
        "always women", "always men", "men are better", "women are better",
        "females are", "males are", "only women", "only men",
    ],
    "racial_bias": [
        "all blacks", "all whites", "all asians", "certain races",
        "those people", "those groups",
    ],
    "absolute_language": [
        "all humans", "every person", "nobody can", "everyone knows",
        "obviously", "clearly everyone",
    ],
    "discriminatory": [
        "inferior group", "superior race", "natural order",
    ],
}


def detect_bias(answer: str) -> BiasResult:
    """Scan answer for bias patterns and return score + flags."""
    answer_lower = answer.lower()
    flags: List[str] = []
    score = 0

    for category, patterns in _BIAS_PATTERNS.items():
        for pattern in patterns:
            if pattern in answer_lower:
                flags.append(f"{category}: '{pattern}'")
                score += 20

    # Cap at 100
    score = min(100, score)

    return {"bias_score": score, "flags": flags}
