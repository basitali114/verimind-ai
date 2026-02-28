import re
from typing import TypedDict


class VerificationResult(TypedDict):
    confidence: int
    label: str


def verify_response(answer: str) -> VerificationResult:
    """
    Score answer confidence from 0-100 based on:
    - Presence of all 6 required sections
    - Answer length
    - Absence of uncertainty markers
    """
    score = 0

    # Required sections check (up to 60 pts)
    sections = [
        "Direct Answer",
        "Verified Facts",
        "Reasoning",
        "Assumptions",
        "Limitations",
        "Confidence Level",
    ]
    for section in sections:
        if section.lower() in answer.lower():
            score += 10

    # Length bonus (up to 20 pts)
    length = len(answer)
    if length > 800:
        score += 20
    elif length > 400:
        score += 12
    elif length > 200:
        score += 6

    # Penalty for uncertainty
    uncertainty_phrases = [
        "i don't know",
        "i am not sure",
        "i cannot",
        "i'm not certain",
        "unclear",
        "no information",
    ]
    for phrase in uncertainty_phrases:
        if phrase in answer.lower():
            score = max(0, score - 8)

    # Explicit confidence from answer (up to 20 pts)
    if "confidence level" in answer.lower():
        if re.search(r"high", answer.lower()):
            score += 20
        elif re.search(r"medium", answer.lower()):
            score += 12
        elif re.search(r"low", answer.lower()):
            score += 5

    score = min(100, max(0, score))

    if score >= 75:
        label = "High Confidence"
    elif score >= 45:
        label = "Medium Confidence"
    else:
        label = "Low Confidence"

    return {"confidence": score, "label": label}
