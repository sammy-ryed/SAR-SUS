"""
Transaction service for handling transaction operations
"""
import csv
import io
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc

from ..models.transaction import Transaction
from ..api.schemas.transaction_schema import TransactionCreate, TransactionResponse


class TransactionService:
    """Service class for transaction operations"""
    
    @staticmethod
    def parse_csv(file_content: str) -> List[TransactionCreate]:
        """
        Parse CSV file content and return list of transaction objects
        
        Expected CSV format:
        transaction_id, account_id, customer_name, transaction_date, 
        transaction_type, amount, recipient_account, recipient_name, description
        """
        transactions = []
        csv_reader = csv.DictReader(io.StringIO(file_content))
        
        for row in csv_reader:
            try:
                # Parse transaction date
                transaction_date = datetime.strptime(
                    row['transaction_date'].strip(), 
                    '%Y-%m-%d %H:%M:%S'
                )
                
                transaction = TransactionCreate(
                    transaction_id=row['transaction_id'].strip(),
                    account_id=row['account_id'].strip(),
                    customer_name=row['customer_name'].strip(),
                    transaction_date=transaction_date,
                    transaction_type=row['transaction_type'].strip(),
                    amount=float(row['amount']),
                    recipient_account=row.get('recipient_account', '').strip() or None,
                    recipient_name=row.get('recipient_name', '').strip() or None,
                    description=row.get('description', '').strip() or None
                )
                transactions.append(transaction)
            except Exception as e:
                print(f"Error parsing row: {row}, Error: {str(e)}")
                continue
        
        return transactions
    
    @staticmethod
    def create_transaction(db: Session, transaction: TransactionCreate) -> Transaction:
        """Create a new transaction in database"""
        db_transaction = Transaction(**transaction.model_dump())
        db.add(db_transaction)
        db.commit()
        db.refresh(db_transaction)
        return db_transaction
    
    @staticmethod
    def bulk_create_transactions(
        db: Session, 
        transactions: List[TransactionCreate]
    ) -> List[Transaction]:
        """Bulk create transactions"""
        db_transactions = []
        for transaction in transactions:
            # Check if transaction already exists
            existing = db.query(Transaction).filter(
                Transaction.transaction_id == transaction.transaction_id
            ).first()
            
            if not existing:
                db_transaction = Transaction(**transaction.model_dump())
                db_transactions.append(db_transaction)
        
        if db_transactions:
            db.bulk_save_objects(db_transactions)
            db.commit()
        
        return db_transactions
    
    @staticmethod
    def get_transactions(
        db: Session, 
        skip: int = 0, 
        limit: int = 100,
        account_id: Optional[str] = None,
        is_suspicious: Optional[bool] = None
    ) -> tuple[List[Transaction], int]:
        """Get paginated list of transactions"""
        query = db.query(Transaction)
        
        if account_id:
            query = query.filter(Transaction.account_id == account_id)
        
        if is_suspicious is not None:
            query = query.filter(Transaction.is_suspicious == is_suspicious)
        
        total = query.count()
        transactions = query.order_by(desc(Transaction.transaction_date)).offset(skip).limit(limit).all()
        
        return transactions, total
    
    @staticmethod
    def get_transaction_by_id(db: Session, transaction_id: str) -> Optional[Transaction]:
        """Get transaction by transaction_id"""
        return db.query(Transaction).filter(
            Transaction.transaction_id == transaction_id
        ).first()
    
    @staticmethod
    def get_transactions_by_ids(
        db: Session, 
        transaction_ids: List[str]
    ) -> List[Transaction]:
        """Get multiple transactions by their IDs"""
        return db.query(Transaction).filter(
            Transaction.transaction_id.in_(transaction_ids)
        ).all()
    
    @staticmethod
    def mark_as_suspicious(
        db: Session, 
        transaction_id: str, 
        reason: str
    ) -> Optional[Transaction]:
        """Mark a transaction as suspicious"""
        transaction = TransactionService.get_transaction_by_id(db, transaction_id)
        if transaction:
            transaction.is_suspicious = True
            transaction.suspicion_reason = reason
            db.commit()
            db.refresh(transaction)
        return transaction
    
    @staticmethod
    def bulk_mark_suspicious(
        db: Session, 
        transaction_ids: List[str], 
        reason: str
    ) -> int:
        """Bulk mark transactions as suspicious"""
        count = db.query(Transaction).filter(
            Transaction.transaction_id.in_(transaction_ids)
        ).update({
            "is_suspicious": True,
            "suspicion_reason": reason
        }, synchronize_session=False)
        db.commit()
        return count
