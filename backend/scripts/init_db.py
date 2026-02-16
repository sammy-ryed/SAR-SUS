"""
Utility script to initialize the database with tables
Run this if you need to reset or initialize the database
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import init_db, engine
from app.models import Transaction, SARNarrative, SARVersion

def main():
    """Initialize database tables"""
    print("Initializing database...")
    
    try:
        init_db()
        print("✅ Database initialized successfully!")
        print("\nCreated tables:")
        print("  - transactions")
        print("  - sar_narratives")
        print("  - sar_versions")
        
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
