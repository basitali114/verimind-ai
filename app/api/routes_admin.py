from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.session import get_db
from app.models.query import Query, Response as ResponseModel, AuditLog

router = APIRouter()


@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    total_queries = db.query(func.count(Query.id)).scalar() or 0
    avg_confidence = db.query(func.avg(ResponseModel.confidence_score)).scalar() or 0
    avg_risk = db.query(func.avg(ResponseModel.risk_score)).scalar() or 0
    avg_bias = db.query(func.avg(ResponseModel.bias_score)).scalar() or 0

    high_confidence = (
        db.query(func.count(ResponseModel.id))
        .filter(ResponseModel.confidence_score >= 75)
        .scalar() or 0
    )
    flagged_risk = (
        db.query(func.count(ResponseModel.id))
        .filter(ResponseModel.risk_score > 0)
        .scalar() or 0
    )

    return {
        "total_queries": total_queries,
        "avg_confidence": round(avg_confidence, 1),
        "avg_risk": round(avg_risk, 1),
        "avg_bias": round(avg_bias, 1),
        "high_confidence_count": high_confidence,
        "flagged_risk_count": flagged_risk,
    }


@router.get("/logs")
def logs(db: Session = Depends(get_db)):
    audit_entries = (
        db.query(AuditLog)
        .order_by(AuditLog.timestamp.desc())
        .limit(50)
        .all()
    )
    return {
        "logs": [
            {
                "id": e.id,
                "event_type": e.event_type,
                "details": e.details,
                "timestamp": e.timestamp.isoformat(),
            }
            for e in audit_entries
        ]
    }
