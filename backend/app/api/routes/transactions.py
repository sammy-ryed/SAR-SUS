"""
Transaction API routes
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import Optional

from ...core.database import get_db
from ...services.transaction_service import TransactionService
from ..schemas.transaction_schema import (
    TransactionResponse,
    TransactionListResponse
)

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.post("/upload")
async def upload_transactions(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload CSV file containing transaction data
    
    Expected CSV format:
    transaction_id, account_id, customer_name, transaction_date, 
    transaction_type, amount, recipient_account, recipient_name, description
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")
    
    try:
        # Read file content
        content = await file.read()
        file_content = content.decode('utf-8')
        
        # Parse CSV
        transactions = TransactionService.parse_csv(file_content)
        
        if not transactions:
            raise HTTPException(status_code=400, detail="No valid transactions found in CSV")
        
        # Bulk create transactions
        created_transactions = TransactionService.bulk_create_transactions(db, transactions)
        
        return {
            "message": f"Successfully uploaded {len(created_transactions)} transactions",
            "total_parsed": len(transactions),
            "total_created": len(created_transactions),
            "skipped": len(transactions) - len(created_transactions)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@router.get("/list", response_model=TransactionListResponse)
def list_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    account_id: Optional[str] = None,
    is_suspicious: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """
    Get paginated list of transactions
    """
    skip = (page - 1) * page_size
    
    transactions, total = TransactionService.get_transactions(
        db=db,
        skip=skip,
        limit=page_size,
        account_id=account_id,
        is_suspicious=is_suspicious
    )
    
    return TransactionListResponse(
        total=total,
        page=page,
        page_size=page_size,
        transactions=transactions
    )


@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db)
):
    """
    Get transaction by ID
    """
    transaction = TransactionService.get_transaction_by_id(db, transaction_id)
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return transaction


@router.post("/{transaction_id}/mark-suspicious")
def mark_transaction_suspicious(
    transaction_id: str,
    reason: str,
    db: Session = Depends(get_db)
):
    """
    Manually mark a transaction as suspicious
    """
    transaction = TransactionService.mark_as_suspicious(db, transaction_id, reason)
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return {
        "message": "Transaction marked as suspicious",
        "transaction": transaction
    }
