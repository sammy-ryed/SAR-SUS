"""
Reasoning Trace API routes - For audit trail and explainability
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ...core.database import get_db
from ...services.reasoning_trace_service import ReasoningTraceService
from pydantic import BaseModel
from datetime import datetime


router = APIRouter(prefix="/reasoning", tags=["reasoning-trace"])


class ReasoningTraceResponse(BaseModel):
    """Response model for reasoning trace"""
    id: int
    sar_id: int
    reasoning_step: str
    step_order: int
    reasoning_explanation: str
    confidence_score: float | None
    llm_provider: str | None
    llm_model: str | None
    llm_tokens_used: int | None
    matched_typologies: List[str] | None
    data_sources: List[str] | None
    created_at: datetime
    
    class Config:
        from_attributes = True


class AuditSummaryResponse(BaseModel):
    """Summary of audit trail for a SAR"""
    sar_id: int
    trace_count: int
    total_tokens: int
    data_sources: List[str]
    typologies: List[str]
    llm_models_used: List[str]
    steps: List[dict]


@router.get("/{sar_id}/traces", response_model=List[ReasoningTraceResponse])
def get_sar_reasoning_traces(
    sar_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all reasoning traces for a SAR narrative
    Shows complete audit trail of AI decisions
    """
    traces = ReasoningTraceService.get_traces_by_sar(db, sar_id)
    
    if not traces:
        return []
    
    return traces


@router.get("/{sar_id}/audit-summary", response_model=AuditSummaryResponse)
def get_audit_summary(
    sar_id: int,
    db: Session = Depends(get_db)
):
    """
    Get human-readable audit summary for a SAR
    Explains what data sources influenced AI decisions
    """
    summary = ReasoningTraceService.get_audit_summary(db, sar_id)
    return summary


@router.get("/trace/{trace_id}")
def get_trace_detail(
    trace_id: int,
    include_prompts: bool = False,
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific reasoning trace
    
    Args:
        trace_id: ID of the reasoning trace
        include_prompts: Whether to include LLM prompts (may be large)
    """
    trace = ReasoningTraceService.get_trace(db, trace_id)
    
    if not trace:
        raise HTTPException(status_code=404, detail="Reasoning trace not found")
    
    result = {
        "id": trace.id,
        "sar_id": trace.sar_id,
        "reasoning_step": trace.reasoning_step,
        "step_order": trace.step_order,
        "reasoning_explanation": trace.reasoning_explanation,
        "confidence_score": trace.confidence_score,
        "llm_provider": trace.llm_provider,
        "llm_model": trace.llm_model,
        "llm_tokens_used": trace.llm_tokens_used,
        "input_data": trace.input_data,
        "data_sources": trace.data_sources,
        "matched_typologies": trace.matched_typologies,
        "regulatory_citations": trace.regulatory_citations,
        "created_at": trace.created_at
    }
    
    if include_prompts:
        result["llm_prompt"] = trace.llm_prompt
        result["llm_response"] = trace.llm_response
    
    return result
