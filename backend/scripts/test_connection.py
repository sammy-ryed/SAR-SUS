"""
Utility script to check database connection
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import engine, SessionLocal
from app.core.config import settings

def main():
    """Test database connection"""
    print(f"Testing connection to: {settings.DATABASE_URL}")
    
    try:
        # Try to connect
        with engine.connect() as connection:
            print("✅ Database connection successful!")
            
        # Try to create a session
        db = SessionLocal()
        db.close()
        print("✅ Database session creation successful!")
        
        return 0
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
