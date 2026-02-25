from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class IncidentCreate(BaseModel):
    title: str = Field(..., min_length=8)
    description: str = Field(..., min_length=20)
    severity: str


class IncidentResponse(BaseModel):
    id: int
    title: str
    description: str
    severity: str
    status: str
    escalation_level: int
    sla_deadline: datetime

    class Config:
        from_attributes = True


class StatusUpdate(BaseModel):
    status: str
    resolution_notes: Optional[str] = None