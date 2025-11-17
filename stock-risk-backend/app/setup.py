"""
Setup script for Stock Risk Analysis Platform
Run this to initialize the database and create default portfolio
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, SessionLocal, Base
from app.db_models.tables import Portfolio
from app.config import get_settings

def setup_database():
    """Create all database tables"""
    print("=" * 60)
    print("Stock Risk Analysis Platform - Database Setup")
    print("=" * 60)
    print()
    
    print("Creating database tables...")
    try:
        Base.metadata.create_all(bind=engine)
        print("✓ Database tables created successfully!")
    except Exception as e:
        print(f"✗ Error creating tables: {str(e)}")
        return False
    
    return True


def create_default_portfolio():
    """Create default portfolio"""
    print("\nCreating default portfolio...")
    db = SessionLocal()
    
    try:
        # Check if portfolio already exists
        existing = db.query(Portfolio).first()
        
        if existing:
            print(f"✓ Portfolio already exists: '{existing.name}' (ID: {existing.id})")
        else:
            # Create new portfolio
            default_portfolio = Portfolio(
                name="My Portfolio",
                description="Default portfolio for stock tracking",
                is_active=True
            )
            db.add(default_portfolio)
            db.commit()
            db.refresh(default_portfolio)
            print(f"✓ Default portfolio created: '{default_portfolio.name}' (ID: {default_portfolio.id})")
        
        return True
        
    except Exception as e:
        print(f"✗ Error creating portfolio: {str(e)}")
        db.rollback()
        return False
    finally:
        db.close()


def print_next_steps():
    """Print next steps for user"""
    settings = get_settings()
    
    print("\n" + "=" * 60)
    print("Setup Complete!")
    print("=" * 60)
    print("\nNext Steps:")
    print("\n1. Start the application:")
    print("   python -m app.main")
    print("\n2. Access the API documentation:")
    print(f"   http://{settings.API_HOST}:{settings.API_PORT}/docs")
    print("\n3. Add your first stock:")
    print("   POST /stocks/add")
    print('   Body: {"ticker": "AAPL"}')
    print("\n4. Add stock to portfolio:")
    print("   POST /portfolio/1/holdings/add")
    print('   Body: {"stock_id": 1, "quantity": 10, "purchase_price": 150.00}')
    print("\n5. Train ML model:")
    print("   POST /analysis/models/train")
    print('   Body: {"force": true}')
    print("\n6. Analyze portfolio risk:")
    print("   GET /analysis/portfolio/1/risk")
    print("\n" + "=" * 60)
    print("\nFor more information, see README.md")
    print("=" * 60)


def main():
    """Main setup function"""
    print("\n")
    
    # Check database connection
    settings = get_settings()
    print(f"Database URL: {settings.DATABASE_URL}")
    print()
    
    # Setup database
    if not setup_database():
        print("\n✗ Setup failed!")
        sys.exit(1)
    
    # Create default portfolio
    if not create_default_portfolio():
        print("\n⚠ Warning: Could not create default portfolio")
    
    # Print next steps
    print_next_steps()


if __name__ == "__main__":
    main()