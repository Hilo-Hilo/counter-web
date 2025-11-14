#!/usr/bin/env python3
"""
Database initialization script.
Run this script to create all tables and seed initial data.

Usage:
    python init_db.py
"""

from database import engine, Base, SessionLocal
from models import User, Counter
import sys


def init_database():
    """Create all tables and seed initial data"""
    print("Creating database tables...")
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("✓ Tables created successfully")
        
        # Seed counter table
        db = SessionLocal()
        try:
            # Check if counter already exists
            counter = db.query(Counter).filter(Counter.id == 1).first()
            if not counter:
                print("Seeding counter table...")
                counter = Counter(id=1, value=0)
                db.add(counter)
                db.commit()
                print("✓ Counter initialized with value 0")
            else:
                print("✓ Counter already exists (value: {})".format(counter.value))
        finally:
            db.close()
        
        print("\n✓ Database initialization complete!")
        print("\nYou can now start the backend server with:")
        print("  uvicorn main:app --reload")
        
    except Exception as e:
        print(f"\n✗ Error initializing database: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    init_database()

