"""
SAR Narrative API routes
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ...core.database import get_db
from ...services.sar_service import SARService
from ...services.narrative_service import NarrativeService
from ...services.transaction_service import TransactionService
from ...services.version_service import VersionService
from ..schemas.sar_schema import (
    SARNarrativeResponse,
    SARGenerateRequest,
    SARSaveRequest,
    SARNarrativeUpdate
)

router = APIRouter(prefix="/sar", tags=["sar"])


@router.post("/generate", response_model=SARNarrativeResponse)
def generate_sar(
    request: SARGenerateRequest,
    db: Session = Depends(get_db)
):
    """
    Generate SAR narrative from suspicious transactions
    """
    # Get transactions
    transactions = TransactionService.get_transactions_by_ids(db, request.transaction_ids)
    
    if not transactions:
        raise HTTPException(status_code=404, detail="No transactions found with provided IDs")
    
    # Generate SAR narrative
    sar = NarrativeService.generate_sar_narrative(db, transactions)
    
    # Create initial version
    VersionService.create_version(
        db=db,
        narrative=sar,
        editor_name=request.editor_name,
        change_description="Initial SAR narrative generated"
    )
    
    # Add version count to response
    version_count = VersionService.get_version_count(db, sar.id)
    sar_dict = SARNarrativeResponse.model_validate(sar).model_dump()
    sar_dict['version_count'] = version_count
    
    return SARNarrativeResponse(**sar_dict)


@router.post("/save")
def save_sar(
    request: SARSaveRequest,
    db: Session = Depends(get_db)
):
    """
    Save a new version of SAR narrative
    """
    # Get the narrative
    sar = SARService.get_sar(db, request.narrative_id)
    
    if not sar:
        raise HTTPException(status_code=404, detail="SAR narrative not found")
    
    # Update narrative if changes provided
    update_data = {}
    if request.summary:
        update_data['summary'] = request.summary
    if request.customer_behavior:
        update_data['customer_behavior'] = request.customer_behavior
    if request.suspicious_pattern:
        update_data['suspicious_pattern'] = request.suspicious_pattern
    if request.risk_explanation:
        update_data['risk_explanation'] = request.risk_explanation
    if request.transaction_timeline:
        update_data['transaction_timeline'] = request.transaction_timeline
    if request.full_narrative:
        update_data['full_narrative'] = request.full_narrative
    
    if update_data:
        sar_update = SARNarrativeUpdate(**update_data)
        sar = SARService.update_sar(db, request.narrative_id, sar_update)
    
    # Create new version
    version = VersionService.create_version(
        db=db,
        narrative=sar,
        editor_name=request.editor_name,
        change_description=request.change_description
    )
    
    return {
        "message": "SAR narrative version saved successfully",
        "version": version
    }


@router.get("/list", response_model=List[SARNarrativeResponse])
def list_sars(
    skip: int = 0,
    limit: int = 100,
    account_id: str = None,
    db: Session = Depends(get_db)
):
    """
    Get list of SAR narratives
    """
    sars = SARService.get_sars(db, skip=skip, limit=limit, account_id=account_id)
    
    # Add version counts
    result = []
    for sar in sars:
        version_count = VersionService.get_version_count(db, sar.id)
        sar_dict = SARNarrativeResponse.model_validate(sar).model_dump()
        sar_dict['version_count'] = version_count
        result.append(SARNarrativeResponse(**sar_dict))
    
    return result


@router.get("/{sar_id}", response_model=SARNarrativeResponse)
def get_sar(
    sar_id: int,
    db: Session = Depends(get_db)
):
    """
    Get SAR narrative by ID
    """
    sar = SARService.get_sar(db, sar_id)
    
    if not sar:
        raise HTTPException(status_code=404, detail="SAR narrative not found")
    
    version_count = VersionService.get_version_count(db, sar.id)
    sar_dict = SARNarrativeResponse.model_validate(sar).model_dump()
    sar_dict['version_count'] = version_count
    
    return SARNarrativeResponse(**sar_dict)


@router.put("/{sar_id}", response_model=SARNarrativeResponse)
def update_sar(
    sar_id: int,
    sar_update: SARNarrativeUpdate,
    db: Session = Depends(get_db)
):
    """
    Update SAR narrative
    """
    sar = SARService.update_sar(db, sar_id, sar_update)
    
    if not sar:
        raise HTTPException(status_code=404, detail="SAR narrative not found")
    
    version_count = VersionService.get_version_count(db, sar.id)
    sar_dict = SARNarrativeResponse.model_validate(sar).model_dump()
    sar_dict['version_count'] = version_count
    
    return SARNarrativeResponse(**sar_dict)


@router.delete("/{sar_id}")
def delete_sar(
    sar_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete SAR narrative
    """
    success = SARService.delete_sar(db, sar_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="SAR narrative not found")
    
    return {"message": "SAR narrative deleted successfully"}
