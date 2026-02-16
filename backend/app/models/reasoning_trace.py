"""
Reasoning Trace Model - Audit trail for AI decisions
"""
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from ..core.database import Base


class ReasoningTrace(Base):
    """
    Stores detailed reasoning trace for AI-generated SAR narratives.
    This provides complete audit trail showing why the LLM made specific decisions.
    """
    __tablename__ = "reasoning_traces"
    
    id = Column(Integer, primary_key=True, index=True)
    sar_id = Column(Integer, ForeignKey("sar_narratives.id"), nullable=False)
    
    # Workflow stage
    reasoning_step = Column(String(100), nullable=False)  # e.g., "Pattern Detection", "Risk Assessment"
    step_order = Column(Integer, nullable=False)  # Sequence of steps
    
    # Input data that influenced this step
    input_data = Column(JSON, nullable=True)  # Transaction IDs, amounts, dates analyzed
    data_sources = Column(JSON, nullable=True)  # Which tables/fields were used
    
    # LLM interaction details
    llm_provider = Column(String(50), nullable=True)  # "openai", "bedrock", etc.
    llm_model = Column(String(100), nullable=True)  # Exact model used
    llm_prompt = Column(Text, nullable=True)  # Exact prompt sent to LLM
    llm_response = Column(Text, nullable=True)  # Raw LLM output
    llm_tokens_used = Column(Integer, nullable=True)  # Token count
    
    # Decision explanation
    reasoning_explanation = Column(Text, nullable=False)  # Human-readable explanation
    confidence_score = Column(Float, nullable=True)  # 0.0 to 1.0
    
    # Regulatory references
    regulatory_citations = Column(JSON, nullable=True)  # FinCEN, BSA/AML references
    matched_typologies = Column(JSON, nullable=True)  # Money laundering patterns matched
    
    # Audit metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    sar_narrative = relationship("SARNarrative", back_populates="reasoning_traces")
    
    def __repr__(self):
        return f"<ReasoningTrace(id={self.id}, sar_id={self.sar_id}, step={self.reasoning_step})>"
