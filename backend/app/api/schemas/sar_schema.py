"""
Pydantic schemas for SAR Narrative API
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class SARNarrativeBase(BaseModel):
    """Base SAR narrative schema"""
    account_id: str
    customer_name: str
    summary: str
    customer_behavior: str
    suspicious_pattern: str
    risk_explanation: str
    transaction_timeline: str
    full_narrative: str


class SARNarrativeCreate(SARNarrativeBase):
    """Schema for creating a SAR narrative"""
    pass


class SARNarrativeUpdate(BaseModel):
    """Schema for updating a SAR narrative"""
    summary: Optional[str] = None
    customer_behavior: Optional[str] = None
    suspicious_pattern: Optional[str] = None
    risk_explanation: Optional[str] = None
    transaction_timeline: Optional[str] = None
    full_narrative: Optional[str] = None
    status: Optional[str] = None


class SARNarrativeResponse(SARNarrativeBase):
    """Schema for SAR narrative response"""
    id: int
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    version_count: int = 0

    class Config:
        from_attributes = True


class SARVersionBase(BaseModel):
    """Base SAR version schema"""
    narrative_id: int
    version_number: int
    editor_name: str
    full_narrative: str
    summary: str
    customer_behavior: str
    suspicious_pattern: str
    risk_explanation: str
    transaction_timeline: str
    change_description: Optional[str] = None


class SARVersionCreate(BaseModel):
    """Schema for creating a SAR version"""
    editor_name: str
    change_description: Optional[str] = None


class SARVersionResponse(SARVersionBase):
    """Schema for SAR version response"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class SARGenerateRequest(BaseModel):
    """Schema for SAR generation request"""
    transaction_ids: List[str]
    editor_name: str = "System"


class SARSaveRequest(BaseModel):
    """Schema for saving SAR narrative"""
    narrative_id: int
    editor_name: str
    change_description: Optional[str] = None
    summary: Optional[str] = None
    customer_behavior: Optional[str] = None
    suspicious_pattern: Optional[str] = None
    risk_explanation: Optional[str] = None
    transaction_timeline: Optional[str] = None
    full_narrative: Optional[str] = None
