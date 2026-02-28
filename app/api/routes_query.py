import json
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.query import Query, Response as ResponseModel, AuditLog
from app.agents import reasoning_agent, factcheck_agent, risk_agent
from app.services.verification_service import verify_response
from app.services.bias_service import detect_bias

router = APIRouter()


class AskRequest(BaseModel):
    question: str


@router.post("/ask")
def ask(request: AskRequest, db: Session = Depends(get_db)):
    question = request.question.strip()

    # === Multi-Agent Pipeline ===
    try:
        # Agent 1: Reasoning (RAG + AI)
        reasoning_result = reasoning_agent.run(question)
        answer = reasoning_result["answer"]
        sources = reasoning_result["sources"]
    except RuntimeError as e:
        err_str = str(e).lower()
        if "quota" in err_str or "429" in err_str or "resource_exhausted" in err_str or "all gemini" in err_str:
            raise HTTPException(
                status_code=503,
                detail="Gemini API rate limit reached. Please wait a moment and try again. (Free tier = 15 req/min)"
            )
        raise HTTPException(status_code=500, detail=f"AI service error: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {e}")

    # Agent 2: FactCheck
    factcheck_result = factcheck_agent.run(answer, sources)

    # Agent 3: Risk Assessment
    risk_result = risk_agent.run(answer)

    # Service: Confidence Verification
    verification_result = verify_response(answer)

    # Service: Bias Detection
    bias_result = detect_bias(answer)

    # === Persist to DB ===
    db_query = Query(question=question)
    db.add(db_query)
    db.flush()

    db_response = ResponseModel(
        query_id=db_query.id,
        answer_text=answer,
        confidence_score=verification_result["confidence"],
        risk_score=risk_result["risk_score"],
        bias_score=bias_result["bias_score"],
        sources=json.dumps(sources),
    )
    db.add(db_response)

    audit = AuditLog(
        event_type="query",
        details=json.dumps({
            "question": question[:120],
            "confidence": verification_result["confidence"],
            "risk": risk_result["risk_score"],
            "bias": bias_result["bias_score"],
        }),
    )
    db.add(audit)
    db.commit()

    return {
        "answer": answer,
        "sources": sources,
        "scores": {
            "confidence": verification_result["confidence"],
            "confidence_label": verification_result["label"],
            "risk": risk_result["risk_score"],
            "legal_flag": risk_result["legal_flag"],
            "bias": bias_result["bias_score"],
            "bias_flags": bias_result["flags"],
            "factual": factcheck_result["factual_score"],
        },
    }


@router.get("/history")
def history(db: Session = Depends(get_db)):
    queries = (
        db.query(Query)
        .order_by(Query.created_at.desc())
        .limit(20)
        .all()
    )
    results = []
    for q in queries:
        r = q.response
        results.append({
            "id": q.id,
            "question": q.question,
            "created_at": q.created_at.isoformat(),
            "answer": r.answer_text[:200] + "..." if r and len(r.answer_text) > 200 else (r.answer_text if r else ""),
            "confidence": r.confidence_score if r else 0,
            "risk": r.risk_score if r else 0,
            "bias": r.bias_score if r else 0,
        })
    return {"history": results}
