"""
Upload elaborate Indian transaction data to the database
Run this script from the backend directory with venv activated
"""
import sys
import csv
from datetime import datetime
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.transaction import Transaction

def upload_transactions():
    """Upload transactions from CSV file"""
    csv_file = Path(__file__).parent.parent / "sample_data" / "transactions_india_elaborate.csv"
    
    if not csv_file.exists():
        print(f"Error: CSV file not found at {csv_file}")
        return
    
    db = SessionLocal()
    try:
        # Count existing transactions
        existing_count = db.query(Transaction).count()
        print(f"Existing transactions in database: {existing_count}")
        
        # Read and upload CSV data
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            transactions_added = 0
            transactions_skipped = 0
            
            for row in reader:
                # Check if transaction already exists
                existing = db.query(Transaction).filter(
                    Transaction.transaction_id == row['transaction_id']
                ).first()
                
                if existing:
                    transactions_skipped += 1
                    continue
                
                # Parse transaction date
                txn_date = datetime.strptime(row['transaction_date'], '%Y-%m-%d %H:%M:%S')
                
                # Create transaction object
                transaction = Transaction(
                    transaction_id=row['transaction_id'],
                    account_id=row['account_id'],
                    customer_name=row['customer_name'],
                    transaction_date=txn_date,
                    transaction_type=row['transaction_type'],
                    amount=float(row['amount']),
                    recipient_account=row['recipient_account'] if row['recipient_account'] else None,
                    recipient_name=row['recipient_name'] if row['recipient_name'] else None,
                    description=row['description'] if row['description'] else None,
                    is_suspicious=False,
                    suspicion_reason=None
                )
                
                db.add(transaction)
                transactions_added += 1
                
                # Commit in batches of 50
                if transactions_added % 50 == 0:
                    db.commit()
                    print(f"Uploaded {transactions_added} transactions...")
            
            # Final commit
            db.commit()
            
            print(f"\n{'='*60}")
            print(f"Upload Complete!")
            print(f"{'='*60}")
            print(f"Transactions added: {transactions_added}")
            print(f"Transactions skipped (already exist): {transactions_skipped}")
            print(f"Total transactions in database: {db.query(Transaction).count()}")
            print(f"\nNow you can test the detection algorithms with Indian data!")
            print(f"\nRun detection: POST http://localhost:8000/api/detect/suspicious")
            
    except Exception as e:
        db.rollback()
        print(f"Error uploading transactions: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    print("="*60)
    print("Indian Transaction Data Upload Script")
    print("="*60)
    print(f"\nUploading elaborate Indian transaction data...")
    print(f"Features: Structuring, Velocity, Offshore, Round-tripping\n")
    upload_transactions()
