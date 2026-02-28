import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base


def _uuid():
    return str(uuid.uuid4())


class Query(Base):
    __tablename__ = "queries"

    id = Column(String, primary_key=True, default=_uuid)
    question = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    response = relationship("Response", back_populates="query", uselist=False)


class Response(Base):
    __tablename__ = "responses"

    id = Column(String, primary_key=True, default=_uuid)
    query_id = Column(String, ForeignKey("queries.id"), nullable=False)
    answer_text = Column(Text, nullable=False)
    confidence_score = Column(Integer, default=0)
    risk_score = Column(Integer, default=0)
    bias_score = Column(Integer, default=0)
    sources = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    query = relationship("Query", back_populates="response")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True, default=_uuid)
    event_type = Column(String, nullable=False)
    details = Column(Text, default="")
    timestamp = Column(DateTime, default=datetime.utcnow)
