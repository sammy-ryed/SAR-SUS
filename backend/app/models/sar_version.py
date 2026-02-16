"""
SAR Version database model for audit trail
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base


class SARVersion(Base):
    """SAR Version model for maintaining audit trail of all narrative changes"""
    __tablename__ = "sar_versions"

    id = Column(Integer, primary_key=True, index=True)
    narrative_id = Column(Integer, ForeignKey("sar_narratives.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    editor_name = Column(String(255), nullable=False)
    full_narrative = Column(Text, nullable=False)
    summary = Column(Text, nullable=False)
    customer_behavior = Column(Text, nullable=False)
    suspicious_pattern = Column(Text, nullable=False)
    risk_explanation = Column(Text, nullable=False)
    transaction_timeline = Column(Text, nullable=False)
    change_description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship to parent narrative
    narrative = relationship("SARNarrative", back_populates="versions")

    def __repr__(self):
        return f"<SARVersion {self.id} - v{self.version_number}>"
