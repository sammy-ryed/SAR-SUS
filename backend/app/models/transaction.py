"""
Transaction database model
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.sql import func
from ..core.database import Base


class Transaction(Base):
    """Transaction model for storing banking transaction data"""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String(100), unique=True, index=True, nullable=False)
    account_id = Column(String(100), index=True, nullable=False)
    customer_name = Column(String(255), nullable=False)
    transaction_date = Column(DateTime, nullable=False)
    transaction_type = Column(String(50), nullable=False)  # deposit, withdrawal, transfer
    amount = Column(Float, nullable=False)
    recipient_account = Column(String(100), nullable=True)
    recipient_name = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    is_suspicious = Column(Boolean, default=False)
    suspicion_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Transaction {self.transaction_id}>"
