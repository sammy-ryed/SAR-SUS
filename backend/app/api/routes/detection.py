"""
Detection API routes
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from ...core.database import get_db
from ...services.detection_service import DetectionService
from ...services.alert_service import AlertService
from ..schemas.transaction_schema import SuspiciousActivityGroup

router = APIRouter(prefix="/detect", tags=["detection"])


@router.post("/suspicious", response_model=List[SuspiciousActivityGroup])
def detect_suspicious_activities(
    create_alerts: bool = True,
    db: Session = Depends(get_db)
):
    """
    Run suspicious activity detection on all transactions
    
    This endpoint runs multiple detection algorithms:
    - High-value transaction detection
    - Velocity anomaly detection (rapid repeated transactions)
    - Structuring detection (similar amounts)
    - High-risk recipient detection
    
    Args:
        create_alerts: Whether to automatically create alerts (default: True)
    
    Returns grouped suspicious activities by account
    """
    suspicious_groups = DetectionService.detect_all_suspicious_activities(db)
    
    # Automatically create alerts for detected suspicious activity
    if create_alerts and suspicious_groups:
        # Convert to dict format for alert service
        alert_data = []
        for group in suspicious_groups:
            alert_data.append({
                "pattern_type": group.pattern_type,
                "account_id": group.account_id,
                "customer_name": group.customer_name,
                "transaction_ids": group.transaction_ids,
                "total_amount": group.total_amount,
                "reason": group.reason
            })
        
        # Generate alerts
        alerts = AlertService.generate_alerts_from_detection(db, alert_data)
        print(f"✅ Created {len(alerts)} alerts from detection")
    
    return suspicious_groups


@router.get("/stats")
def get_detection_stats(
    db: Session = Depends(get_db)
):
    """
    Get statistics about detection results
    """
    from ...models.transaction import Transaction
    
    total_transactions = db.query(Transaction).count()
    suspicious_transactions = db.query(Transaction).filter(
        Transaction.is_suspicious == True
    ).count()
    
    return {
        "total_transactions": total_transactions,
        "suspicious_transactions": suspicious_transactions,
        "suspicious_percentage": round((suspicious_transactions / total_transactions * 100), 2) if total_transactions > 0 else 0
    }
