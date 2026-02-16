"""
SAR Narrative database model
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base


class SARNarrative(Base):
    """SAR Narrative model for storing suspicious activity reports"""
    __tablename__ = "sar_narratives"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(String(100), index=True, nullable=False)
    customer_name = Column(String(255), nullable=False)
    summary = Column(Text, nullable=False)
    customer_behavior = Column(Text, nullable=False)
    suspicious_pattern = Column(Text, nullable=False)
    risk_explanation = Column(Text, nullable=False)
    transaction_timeline = Column(Text, nullable=False)
    full_narrative = Column(Text, nullable=False)
    status = Column(String(50), default="draft")  # draft, submitted, archived
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationship to versions
    versions = relationship("SARVersion", back_populates="narrative", cascade="all, delete-orphan")
    
    # Relationship to reasoning traces (audit trail)
    reasoning_traces = relationship("ReasoningTrace", back_populates="sar_narrative", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<SARNarrative {self.id} - {self.customer_name}>"
