"""
Alert API routes - Managing suspicious activity alerts
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from ...core.database import get_db
from ...services.alert_service import AlertService


router = APIRouter(prefix="/alerts", tags=["alerts"])


class AlertResponse(BaseModel):
    """Response model for alert"""
    id: int
    alert_type: str
    severity: str
    title: str
    description: str
    account_id: str
    customer_name: str
    transaction_count: int
    total_amount: float
    risk_score: float | None
    status: str
    assigned_to: str | None
    sar_generated: bool
    sar_id: int | None
    detected_at: datetime
    acknowledged_at: datetime | None
    resolved_at: datetime | None
    
    class Config:
        from_attributes = True


class AcknowledgeAlertRequest(BaseModel):
    """Request to acknowledge alert"""
    assigned_to: str


class ResolveAlertRequest(BaseModel):
    """Request to resolve alert"""
    resolution: str  # 'resolved' or 'false_positive'
    analyst_notes: Optional[str] = None
    sar_id: Optional[int] = None


@router.get("/list", response_model=List[AlertResponse])
def list_alerts(
    status: Optional[str] = None,
    severity: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get list of alerts with optional filtering
    
    Query params:
        - status: Filter by status (new, acknowledged, investigating, resolved, false_positive)
        - severity: Filter by severity (low, medium, high, critical)
    """
    alerts = AlertService.get_alerts(db, status=status, severity=severity, skip=skip, limit=limit)
    return alerts


@router.get("/statistics")
def get_alert_statistics(db: Session = Depends(get_db)):
    """Get alert dashboard statistics"""
    return AlertService.get_alert_statistics(db)


@router.get("/{alert_id}", response_model=AlertResponse)
def get_alert(
    alert_id: int,
    db: Session = Depends(get_db)
):
    """Get alert by ID"""
    alert = AlertService.get_alert(db, alert_id)
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return alert


@router.post("/{alert_id}/acknowledge", response_model=AlertResponse)
def acknowledge_alert(
    alert_id: int,
    request: AcknowledgeAlertRequest,
    db: Session = Depends(get_db)
):
    """Acknowledge an alert and assign to analyst"""
    alert = AlertService.acknowledge_alert(db, alert_id, request.assigned_to)
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return alert


@router.post("/{alert_id}/resolve", response_model=AlertResponse)
def resolve_alert(
    alert_id: int,
    request: ResolveAlertRequest,
    db: Session = Depends(get_db)
):
    """Resolve an alert"""
    if request.resolution not in ["resolved", "false_positive"]:
        raise HTTPException(
            status_code=400, 
            detail="Resolution must be 'resolved' or 'false_positive'"
        )
    
    alert = AlertService.resolve_alert(
        db, 
        alert_id, 
        request.resolution,
        request.analyst_notes,
        request.sar_id
    )
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return alert


@router.delete("/{alert_id}")
def delete_alert(
    alert_id: int,
    db: Session = Depends(get_db)
):
    """Delete an alert"""
    alert = AlertService.get_alert(db, alert_id)
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    db.delete(alert)
    db.commit()
    
    return {"message": "Alert deleted successfully"}
