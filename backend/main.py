from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional

import models
import schemas
from database import engine, SessionLocal

models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_user(x_role: str = Header(...), x_user: str = Header(...)):
    if x_role not in ["reporter", "resolver", "admin"]:
        raise HTTPException(status_code=403, detail="Invalid role")
    return {"role": x_role, "user": x_user}

SEVERITY_HOURS = {
    "LOW": 0.001,
    "MEDIUM": 0.001,
    "HIGH": 0.001,
    "CRITICAL": 0.001
}

ALLOWED_TRANSITIONS = {
    "OPEN": ["ASSIGNED", "ESCALATED"],
    "ASSIGNED": ["IN_PROGRESS", "ESCALATED"],
    "IN_PROGRESS": ["RESOLVED", "ESCALATED"],
    "RESOLVED": ["CLOSED"],
    "CLOSED": [],
    "ESCALATED": []
}

@app.post("/incidents", response_model=schemas.IncidentResponse)
def create_incident(
    incident: schemas.IncidentCreate,
    db: Session = Depends(get_db),
    user=Depends(get_user)
):
    if user["role"] != "reporter":
        raise HTTPException(status_code=403, detail="Only reporters can create incidents")

    if incident.severity not in SEVERITY_HOURS:
        raise HTTPException(status_code=422, detail="Invalid severity")

    created_at = datetime.utcnow()
    sla_deadline = created_at + timedelta(hours=SEVERITY_HOURS[incident.severity])

    new_incident = models.Incident(
        title=incident.title.strip(),
        description=incident.description.strip(),
        severity=incident.severity,
        reported_by=user["user"],
        sla_deadline=sla_deadline,
        status="OPEN",
        escalation_level=0
    )

    db.add(new_incident)
    db.commit()
    db.refresh(new_incident)

    return new_incident


def check_and_escalate(incident, db: Session):
    now = datetime.utcnow()

    if (
        now > incident.sla_deadline and
        incident.status not in ["RESOLVED", "CLOSED"] and
        incident.escalation_level < 2
    ):
        previous_status = incident.status

        incident.escalation_level += 1
        incident.status = "ESCALATED"

        if incident.escalation_level == 2:
            incident.assigned_to = "admin"

        db.commit()

        audit = models.AuditLog(
            incident_id=incident.id,
            previous_status=previous_status,
            new_status="ESCALATED",
            changed_by="SYSTEM"
        )
        db.add(audit)
        db.commit()


@app.get("/incidents", response_model=list[schemas.IncidentResponse])
def get_incidents(
    db: Session = Depends(get_db),
    user=Depends(get_user)
):
    if user["role"] == "reporter":
        incidents = db.query(models.Incident).filter(
            models.Incident.reported_by == user["user"]
        ).all()

    elif user["role"] == "resolver":
        incidents = db.query(models.Incident).filter(
            models.Incident.assigned_to == user["user"]
        ).all()

    else:  # admin
        incidents = db.query(models.Incident).all()

    for incident in incidents:
        check_and_escalate(incident, db)

    return incidents

@app.patch("/incidents/{incident_id}/assign")
def assign_incident(
    incident_id: int,
    resolver_id: str,
    db: Session = Depends(get_db),
    user=Depends(get_user)
):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Only admin can assign")

    incident = db.query(models.Incident).filter(
        models.Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    if incident.status != "OPEN":
        raise HTTPException(status_code=409, detail="Only OPEN incidents can be assigned")

    previous_status = incident.status

    incident.assigned_to = resolver_id
    incident.status = "ASSIGNED"

    db.commit()

    audit = models.AuditLog(
        incident_id=incident.id,
        previous_status=previous_status,
        new_status="ASSIGNED",
        changed_by=user["user"]
    )
    db.add(audit)
    db.commit()

    return {"message": "Assigned successfully"}


@app.patch("/incidents/{incident_id}/status")
def update_status(
    incident_id: int,
    status_update: schemas.StatusUpdate,
    db: Session = Depends(get_db),
    user=Depends(get_user)
):
    incident = db.query(models.Incident).filter(
        models.Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    new_status = status_update.status

    if new_status not in ALLOWED_TRANSITIONS.get(incident.status, []):
        raise HTTPException(status_code=409, detail="Invalid status transition")

    # Role checks
    if new_status == "IN_PROGRESS" and user["role"] != "resolver":
        raise HTTPException(status_code=403, detail="Only resolver can start work")

    if new_status == "RESOLVED":
        if user["role"] != "resolver":
            raise HTTPException(status_code=403, detail="Only resolver can resolve")
        if not status_update.resolution_notes or not status_update.resolution_notes.strip():
            raise HTTPException(status_code=422, detail="Resolution notes required")

        incident.resolution_notes = status_update.resolution_notes

    previous_status = incident.status
    incident.status = new_status

    db.commit()

    audit = models.AuditLog(
        incident_id=incident.id,
        previous_status=previous_status,
        new_status=new_status,
        changed_by=user["user"]
    )
    db.add(audit)
    db.commit()

    return {"message": "Status updated"}


@app.patch("/incidents/{incident_id}/close")
def close_incident(
    incident_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_user)
):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Only admin can close")

    incident = db.query(models.Incident).filter(
        models.Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    if incident.status != "RESOLVED":
        raise HTTPException(status_code=409, detail="Only RESOLVED incidents can be closed")

    previous_status = incident.status
    incident.status = "CLOSED"

    db.commit()

    audit = models.AuditLog(
        incident_id=incident.id,
        previous_status=previous_status,
        new_status="CLOSED",
        changed_by=user["user"]
    )
    db.add(audit)
    db.commit()

    return {"message": "Incident closed"}


@app.get("/incidents/{incident_id}/history")
def get_incident_history(
    incident_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_user)
):
    # Role restriction
    if user["role"] not in ["admin", "resolver"]:
        raise HTTPException(status_code=403, detail="Not authorized to view history")

    incident = db.query(models.Incident).filter(
        models.Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    logs = db.query(models.AuditLog).filter(
        models.AuditLog.incident_id == incident_id
    ).order_by(models.AuditLog.timestamp.asc()).all()

    return logs