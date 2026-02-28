from app.services.rag_service import retrieve
from app.services.ai_service import call_ai


def run(question: str) -> dict:
    """
    Reasoning Agent: retrieves context and calls AI to produce structured answer.
    Returns: {answer: str, sources: list[str]}
    """
    sources = retrieve(question, k=3)
    answer = call_ai(question, sources)
    return {"answer": answer, "sources": sources}
