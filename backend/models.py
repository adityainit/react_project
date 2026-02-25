from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from database import Base

class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(String, nullable=False)
    reported_by = Column(String, nullable=False)
    assigned_to = Column(String, nullable=True)
    status = Column(String, default="OPEN")
    escalation_level = Column(Integer, default=0)
    sla_deadline = Column(DateTime, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    resolution_notes = Column(Text, nullable=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"))
    previous_status = Column(String)
    new_status = Column(String)
    changed_by = Column(String)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    reason = Column(Text, nullable=True)