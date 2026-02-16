"""
Alert Model - For tracking suspicious activity alerts
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, JSON
from sqlalchemy.sql import func
from ..core.database import Base


class Alert(Base):
    """Alert model for suspicious activity notifications"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Alert details
    alert_type = Column(String(50), nullable=False, index=True)  # high_value, velocity, structuring, etc.
    severity = Column(String(20), nullable=False, index=True)  # low, medium, high, critical
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    
    # Associated data
    account_id = Column(String(100), index=True, nullable=False)
    customer_name = Column(String(255), nullable=False)
    transaction_ids = Column(JSON, nullable=False)  # List of transaction IDs
    
    # Metrics
    transaction_count = Column(Integer, nullable=False)
    total_amount = Column(Float, nullable=False)
    risk_score = Column(Float, nullable=True)  # 0.0 to 1.0
    
    # Alert status
    status = Column(String(50), default="new", index=True)  # new, acknowledged, investigating, resolved, false_positive
    assigned_to = Column(String(255), nullable=True)  # Analyst assigned
    
    # Actions taken
    sar_generated = Column(Boolean, default=False)
    sar_id = Column(Integer, nullable=True)  # Link to SAR if created
    
    # Notifications
    notification_sent = Column(Boolean, default=False)
    notification_channels = Column(JSON, nullable=True)  # ["email", "sms", "webhook"]
    
    # Timestamps
    detected_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    acknowledged_at = Column(DateTime(timezone=True), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Notes
    analyst_notes = Column(Text, nullable=True)
    
    def __repr__(self):
        return f"<Alert {self.id} - {self.alert_type} - {self.severity}>"
