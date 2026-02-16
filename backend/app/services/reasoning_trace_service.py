"""
Reasoning Trace Service - Managing AI decision audit trails
"""
from typing import List, Dict, Optional
from sqlalchemy.orm import Session

from ..models.reasoning_trace import ReasoningTrace


class ReasoningTraceService:
    """Service for managing reasoning traces (audit trail)"""
    
    @staticmethod
    def create_trace(
        db: Session,
        sar_id: int,
        trace_data: Dict
    ) -> ReasoningTrace:
        """
        Create a new reasoning trace entry
        
        Args:
            db: Database session
            sar_id: SAR narrative ID
            trace_data: Dictionary containing trace information
        """
        trace = ReasoningTrace(
            sar_id=sar_id,
            reasoning_step=trace_data.get("reasoning_step"),
            step_order=trace_data.get("step_order", 0),
            input_data=trace_data.get("input_data"),
            data_sources=trace_data.get("data_sources"),
            llm_provider=trace_data.get("llm_provider"),
            llm_model=trace_data.get("llm_model"),
            llm_prompt=trace_data.get("llm_prompt"),
            llm_response=trace_data.get("llm_response"),
            llm_tokens_used=trace_data.get("llm_tokens_used"),
            reasoning_explanation=trace_data.get("reasoning_explanation", ""),
            confidence_score=trace_data.get("confidence_score"),
            regulatory_citations=trace_data.get("regulatory_citations"),
            matched_typologies=trace_data.get("matched_typologies")
        )
        
        db.add(trace)
        db.commit()
        db.refresh(trace)
        return trace
    
    @staticmethod
    def get_traces_by_sar(
        db: Session,
        sar_id: int
    ) -> List[ReasoningTrace]:
        """Get all reasoning traces for a SAR narrative, ordered by step"""
        return db.query(ReasoningTrace)\
            .filter(ReasoningTrace.sar_id == sar_id)\
            .order_by(ReasoningTrace.step_order)\
            .all()
    
    @staticmethod
    def get_trace(
        db: Session,
        trace_id: int
    ) -> Optional[ReasoningTrace]:
        """Get a specific reasoning trace by ID"""
        return db.query(ReasoningTrace)\
            .filter(ReasoningTrace.id == trace_id)\
            .first()
    
    @staticmethod
    def get_audit_summary(
        db: Session,
        sar_id: int
    ) -> Dict:
        """
        Get human-readable audit summary for a SAR
        
        Returns:
            Dictionary with summary of AI decisions and data sources
        """
        traces = ReasoningTraceService.get_traces_by_sar(db, sar_id)
        
        if not traces:
            return {
                "sar_id": sar_id,
                "trace_count": 0,
                "steps": [],
                "total_tokens": 0,
                "data_sources": [],
                "typologies": [],
                "llm_models_used": []
            }
        
        # Aggregate information
        all_data_sources = set()
        all_typologies = set()
        all_models = set()
        total_tokens = 0
        
        steps = []
        for trace in traces:
            if trace.data_sources:
                all_data_sources.update(trace.data_sources)
            if trace.matched_typologies:
                all_typologies.update(trace.matched_typologies)
            if trace.llm_model:
                all_models.add(trace.llm_model)
            if trace.llm_tokens_used:
                total_tokens += trace.llm_tokens_used
            
            steps.append({
                "step": trace.reasoning_step,
                "order": trace.step_order,
                "explanation": trace.reasoning_explanation,
                "confidence": trace.confidence_score,
                "model": trace.llm_model
            })
        
        return {
            "sar_id": sar_id,
            "trace_count": len(traces),
            "steps": steps,
            "total_tokens": total_tokens,
            "data_sources": list(all_data_sources),
            "typologies": list(all_typologies),
            "llm_models_used": list(all_models)
        }
