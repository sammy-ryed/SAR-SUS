"""
Version Service for managing SAR narrative versions (audit trail)
"""
from typing import List, Optional
from sqlalchemy.orm import Session

from ..models.sar_narrative import SARNarrative
from ..models.sar_version import SARVersion


class VersionService:
    """Service for managing SAR narrative versions and audit trail"""
    
    @staticmethod
    def create_version(
        db: Session,
        narrative: SARNarrative,
        editor_name: str,
        change_description: Optional[str] = None
    ) -> SARVersion:
        """
        Create a new version of a SAR narrative
        """
        # Get current version number
        latest_version = db.query(SARVersion).filter(
            SARVersion.narrative_id == narrative.id
        ).order_by(SARVersion.version_number.desc()).first()
        
        next_version_number = 1 if not latest_version else latest_version.version_number + 1
        
        # Create new version
        version = SARVersion(
            narrative_id=narrative.id,
            version_number=next_version_number,
            editor_name=editor_name,
            full_narrative=narrative.full_narrative,
            summary=narrative.summary,
            customer_behavior=narrative.customer_behavior,
            suspicious_pattern=narrative.suspicious_pattern,
            risk_explanation=narrative.risk_explanation,
            transaction_timeline=narrative.transaction_timeline,
            change_description=change_description or f"Version {next_version_number} created"
        )
        
        db.add(version)
        db.commit()
        db.refresh(version)
        
        return version
    
    @staticmethod
    def get_versions(
        db: Session,
        narrative_id: int
    ) -> List[SARVersion]:
        """
        Get all versions for a narrative, ordered by version number (newest first)
        """
        return db.query(SARVersion).filter(
            SARVersion.narrative_id == narrative_id
        ).order_by(SARVersion.version_number.desc()).all()
    
    @staticmethod
    def get_version_by_id(
        db: Session,
        version_id: int
    ) -> Optional[SARVersion]:
        """
        Get a specific version by ID
        """
        return db.query(SARVersion).filter(
            SARVersion.id == version_id
        ).first()
    
    @staticmethod
    def get_version_count(
        db: Session,
        narrative_id: int
    ) -> int:
        """
        Get total number of versions for a narrative
        """
        return db.query(SARVersion).filter(
            SARVersion.narrative_id == narrative_id
        ).count()
    
    @staticmethod
    def compare_versions(
        db: Session,
        version_id_1: int,
        version_id_2: int
    ) -> dict:
        """
        Compare two versions and return differences
        """
        version1 = VersionService.get_version_by_id(db, version_id_1)
        version2 = VersionService.get_version_by_id(db, version_id_2)
        
        if not version1 or not version2:
            return {"error": "One or both versions not found"}
        
        differences = {
            "version_1": {
                "id": version1.id,
                "version_number": version1.version_number,
                "created_at": version1.created_at,
                "editor_name": version1.editor_name
            },
            "version_2": {
                "id": version2.id,
                "version_number": version2.version_number,
                "created_at": version2.created_at,
                "editor_name": version2.editor_name
            },
            "changes": {
                "summary_changed": version1.summary != version2.summary,
                "customer_behavior_changed": version1.customer_behavior != version2.customer_behavior,
                "suspicious_pattern_changed": version1.suspicious_pattern != version2.suspicious_pattern,
                "risk_explanation_changed": version1.risk_explanation != version2.risk_explanation,
                "transaction_timeline_changed": version1.transaction_timeline != version2.transaction_timeline,
                "full_narrative_changed": version1.full_narrative != version2.full_narrative
            }
        }
        
        return differences
