"""
SAR Service for managing SAR narratives
"""
from typing import List, Optional
from sqlalchemy.orm import Session

from ..models.sar_narrative import SARNarrative
from ..api.schemas.sar_schema import SARNarrativeCreate, SARNarrativeUpdate


class SARService:
    """Service for SAR narrative CRUD operations"""
    
    @staticmethod
    def create_sar(db: Session, sar: SARNarrativeCreate) -> SARNarrative:
        """Create a new SAR narrative"""
        db_sar = SARNarrative(**sar.model_dump())
        db.add(db_sar)
        db.commit()
        db.refresh(db_sar)
        return db_sar
    
    @staticmethod
    def get_sar(db: Session, sar_id: int) -> Optional[SARNarrative]:
        """Get SAR narrative by ID"""
        return db.query(SARNarrative).filter(SARNarrative.id == sar_id).first()
    
    @staticmethod
    def get_sars(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        account_id: Optional[str] = None
    ) -> List[SARNarrative]:
        """Get list of SAR narratives"""
        query = db.query(SARNarrative)
        
        if account_id:
            query = query.filter(SARNarrative.account_id == account_id)
        
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def update_sar(
        db: Session,
        sar_id: int,
        sar_update: SARNarrativeUpdate
    ) -> Optional[SARNarrative]:
        """Update SAR narrative"""
        db_sar = SARService.get_sar(db, sar_id)
        
        if not db_sar:
            return None
        
        update_data = sar_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_sar, field, value)
        
        db.commit()
        db.refresh(db_sar)
        return db_sar
    
    @staticmethod
    def delete_sar(db: Session, sar_id: int) -> bool:
        """Delete SAR narrative"""
        db_sar = SARService.get_sar(db, sar_id)
        
        if not db_sar:
            return False
        
        db.delete(db_sar)
        db.commit()
        return True
