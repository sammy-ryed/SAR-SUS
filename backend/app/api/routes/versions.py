"""
SAR Version API routes (Audit Trail)
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ...core.database import get_db
from ...services.version_service import VersionService
from ..schemas.sar_schema import SARVersionResponse

router = APIRouter(prefix="/sar/versions", tags=["sar-versions"])


@router.get("/{narrative_id}", response_model=List[SARVersionResponse])
def get_versions(
    narrative_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all versions for a SAR narrative (audit trail)
    """
    versions = VersionService.get_versions(db, narrative_id)
    
    if not versions:
        return []
    
    return versions


@router.get("/version/{version_id}", response_model=SARVersionResponse)
def get_version(
    version_id: int,
    db: Session = Depends(get_db)
):
    """
    Get specific version by ID
    """
    version = VersionService.get_version_by_id(db, version_id)
    
    if not version:
        raise HTTPException(status_code=404, detail="Version not found")
    
    return version


@router.get("/compare/{version_id_1}/{version_id_2}")
def compare_versions(
    version_id_1: int,
    version_id_2: int,
    db: Session = Depends(get_db)
):
    """
    Compare two versions and show differences
    """
    comparison = VersionService.compare_versions(db, version_id_1, version_id_2)
    
    if "error" in comparison:
        raise HTTPException(status_code=404, detail=comparison["error"])
    
    return comparison
