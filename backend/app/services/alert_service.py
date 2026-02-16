"""
Alert Service - Managing suspicious activity alerts
"""
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from ..models.alert import Alert
from ..models.transaction import Transaction


class AlertService:
    """Service for creating and managing alerts"""
    
    @staticmethod
    def create_alert(
        db: Session,
        alert_type: str,
        severity: str,
        title: str,
        description: str,
        account_id: str,
        customer_name: str,
        transaction_ids: List[str],
        transaction_count: int,
        total_amount: float,
        risk_score: Optional[float] = None
    ) -> Alert:
        """
        Create a new suspicious activity alert
        
        Args:
            db: Database session
            alert_type: Type of alert (high_value, velocity, structuring, high_risk_recipients)
            severity: Alert severity (low, medium, high, critical)
            title: Alert title
            description: Detailed description
            account_id: Account ID
            customer_name: Customer name
            transaction_ids: List of transaction IDs involved
            transaction_count: Number of transactions
            total_amount: Total amount involved
            risk_score: Optional risk score (0.0 to 1.0)
        """
        alert = Alert(
            alert_type=alert_type,
            severity=severity,
            title=title,
            description=description,
            account_id=account_id,
            customer_name=customer_name,
            transaction_ids=transaction_ids,
            transaction_count=transaction_count,
            total_amount=total_amount,
            risk_score=risk_score,
            status="new",
            notification_sent=False
        )
        
        db.add(alert)
        db.commit()
        db.refresh(alert)
        
        return alert
    
    @staticmethod
    def generate_alerts_from_detection(
        db: Session,
        suspicious_groups: List[Dict]
    ) -> List[Alert]:
        """
        Create alerts from detection service results
        
        Args:
            db: Database session
            suspicious_groups: List of suspicious activity groups from detection
        
        Returns:
            List of created alerts
        """
        alerts = []
        
        for group in suspicious_groups:
            # Determine severity based on pattern type and amount
            severity = AlertService._calculate_severity(
                group.get("pattern_type"),
                group.get("total_amount", 0)
            )
            
            alert = AlertService.create_alert(
                db=db,
                alert_type=group.get("pattern_type", "unknown").lower().replace(" ", "_"),
                severity=severity,
                title=f"{group.get('pattern_type')} Detected - {group.get('customer_name')}",
                description=group.get("reason", "Suspicious activity detected"),
                account_id=group.get("account_id"),
                customer_name=group.get("customer_name"),
                transaction_ids=group.get("transaction_ids", []),
                transaction_count=len(group.get("transaction_ids", [])),
                total_amount=group.get("total_amount", 0),
                risk_score=AlertService._calculate_risk_score(group)
            )
            
            alerts.append(alert)
        
        return alerts
    
    @staticmethod
    def _calculate_severity(pattern_type: str, total_amount: float) -> str:
        """Calculate alert severity based on pattern and amount"""
        
        # Structuring is always high severity
        if "structuring" in pattern_type.lower():
            return "high"
        
        # High-risk recipients are critical
        if "high-risk" in pattern_type.lower():
            return "critical"
        
        # Amount-based severity
        if total_amount > 100000:
            return "critical"
        elif total_amount > 50000:
            return "high"
        elif total_amount > 25000:
            return "medium"
        else:
            return "low"
    
    @staticmethod
    def _calculate_risk_score(group: Dict) -> float:
        """Calculate risk score (0.0 to 1.0) based on various factors"""
        
        score = 0.0
        
        # Pattern type weights
        pattern_weights = {
            "structuring": 0.4,
            "high-risk recipients": 0.5,
            "velocity anomaly": 0.3,
            "high-value transactions": 0.2
        }
        
        pattern_type = group.get("pattern_type", "").lower()
        for pattern, weight in pattern_weights.items():
            if pattern in pattern_type:
                score += weight
                break
        
        # Amount factor (0.0 to 0.3)
        total_amount = group.get("total_amount", 0)
        if total_amount > 100000:
            score += 0.3
        elif total_amount > 50000:
            score += 0.2
        elif total_amount > 25000:
            score += 0.1
        
        # Transaction count factor (0.0 to 0.2)
        txn_count = len(group.get("transaction_ids", []))
        if txn_count >= 10:
            score += 0.2
        elif txn_count >= 5:
            score += 0.1
        
        return min(score, 1.0)  # Cap at 1.0
    
    @staticmethod
    def get_alerts(
        db: Session,
        status: Optional[str] = None,
        severity: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Alert]:
        """Get alerts with optional filtering"""
        
        query = db.query(Alert)
        
        if status:
            query = query.filter(Alert.status == status)
        
        if severity:
            query = query.filter(Alert.severity == severity)
        
        return query.order_by(Alert.detected_at.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_alert(db: Session, alert_id: int) -> Optional[Alert]:
        """Get alert by ID"""
        return db.query(Alert).filter(Alert.id == alert_id).first()
    
    @staticmethod
    def acknowledge_alert(
        db: Session,
        alert_id: int,
        assigned_to: str
    ) -> Optional[Alert]:
        """Acknowledge an alert and assign to analyst"""
        
        alert = AlertService.get_alert(db, alert_id)
        if not alert:
            return None
        
        alert.status = "acknowledged"
        alert.assigned_to = assigned_to
        alert.acknowledged_at = datetime.utcnow()
        
        db.commit()
        db.refresh(alert)
        
        return alert
    
    @staticmethod
    def resolve_alert(
        db: Session,
        alert_id: int,
        resolution: str,
        analyst_notes: Optional[str] = None,
        sar_id: Optional[int] = None
    ) -> Optional[Alert]:
        """Resolve an alert"""
        
        alert = AlertService.get_alert(db, alert_id)
        if not alert:
            return None
        
        alert.status = resolution  # 'resolved' or 'false_positive'
        alert.resolved_at = datetime.utcnow()
        
        if analyst_notes:
            alert.analyst_notes = analyst_notes
        
        if sar_id:
            alert.sar_generated = True
            alert.sar_id = sar_id
        
        db.commit()
        db.refresh(alert)
        
        return alert
    
    @staticmethod
    def get_alert_statistics(db: Session) -> Dict:
        """Get alert statistics dashboard"""
        
        total_alerts = db.query(Alert).count()
        new_alerts = db.query(Alert).filter(Alert.status == "new").count()
        high_severity = db.query(Alert).filter(Alert.severity.in_(["high", "critical"])).count()
        resolved = db.query(Alert).filter(Alert.status == "resolved").count()
        
        return {
            "total_alerts": total_alerts,
            "new_alerts": new_alerts,
            "high_severity_alerts": high_severity,
            "resolved_alerts": resolved,
            "resolution_rate": (resolved / total_alerts * 100) if total_alerts > 0 else 0
        }
