"""
Pydantic schemas for Transaction API
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class TransactionBase(BaseModel):
    """Base transaction schema"""
    transaction_id: str
    account_id: str
    customer_name: str
    transaction_date: datetime
    transaction_type: str
    amount: float
    recipient_account: Optional[str] = None
    recipient_name: Optional[str] = None
    description: Optional[str] = None


class TransactionCreate(TransactionBase):
    """Schema for creating a transaction"""
    pass


class TransactionResponse(TransactionBase):
    """Schema for transaction response"""
    id: int
    is_suspicious: bool = False
    suspicion_reason: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TransactionListResponse(BaseModel):
    """Schema for paginated transaction list"""
    total: int
    page: int
    page_size: int
    transactions: list[TransactionResponse]


class SuspiciousActivityGroup(BaseModel):
    """Schema for grouped suspicious activities"""
    account_id: str
    customer_name: str
    pattern_type: str
    transaction_ids: list[str]
    total_amount: float
    reason: str
    transactions: list[TransactionResponse]
