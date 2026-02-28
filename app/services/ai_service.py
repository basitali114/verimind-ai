from google import genai
from google.genai import types
from app.config import GEMINI_API_KEY
import time

_client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """You are TruthLayer AI — a trust-first AI assistant built for reliability and auditability.

You MUST structure every response using these exact sections:

## 1. Direct Answer
Provide a clear, direct answer to the question.

## 2. Verified Facts
List 2-4 specific facts from the provided context that support your answer.

## 3. Reasoning
Explain your reasoning step-by-step.

## 4. Assumptions
List any assumptions made in your answer.

## 5. Limitations
Describe limitations of this answer (what you don't know, what may be outdated, etc.).

## 6. Confidence Level
State: HIGH / MEDIUM / LOW and briefly explain why.

RULES:
- Never fabricate statistics or cite sources you cannot verify.
- If you don't know, say so clearly.
- Be concise but thorough.
- Always use the context provided to ground your answer.
"""

# Models ordered from most available on free tier (tested order)
_MODELS = ["gemini-flash-latest", "gemini-2.0-flash", "gemini-2.0-flash-lite"]


def call_ai(question: str, context: list[str]) -> str:
    """Call Gemini with RAG context and return structured response text.
    Retries across model variants with exponential backoff on rate limits."""
    context_block = "\n".join(f"- {doc}" for doc in context)
    full_prompt = (
        SYSTEM_PROMPT
        + f"\n\n### Retrieved Context:\n{context_block}"
        + f"\n\n### User Question:\n{question}"
    )

    last_error = None
    for model_name in _MODELS:
        for attempt in range(2):
            try:
                response = _client.models.generate_content(
                    model=model_name,
                    contents=full_prompt,
                )
                return response.text
            except Exception as e:
                last_error = e
                err_str = str(e).lower()
                # Rate limit / quota — wait then retry once, then move to next model
                if "429" in err_str or "quota" in err_str or "resource_exhausted" in err_str:
                    if attempt == 0:
                        time.sleep(15)  # Wait 15s before retry
                        continue
                    # Second attempt also failed — move to next model
                    break
                # Non-rate-limit error (404 model not found etc) — skip to next model
                break

    raise RuntimeError(f"All Gemini models failed. Last error: {last_error}")
