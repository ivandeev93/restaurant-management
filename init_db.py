#!/usr/bin/env python3
"""
Initialize database for production deployment
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DatabaseManager
from utils.csv_handler import CSVHandler

def init_production_db():
    """Initialize database with sample data for production"""
    print("🔧 Initializing production database...")
    
    try:
        # Initialize database manager
        db_manager = DatabaseManager("restaurant.db")
        csv_handler = CSVHandler(db_manager)
        
        # Import sample data if CSV file exists
        csv_file = os.path.join("data", "sample_menu.csv")
        if os.path.exists(csv_file):
            print(f"📥 Importing sample menu from {csv_file}...")
            results = csv_handler.import_menu_from_csv(csv_file, update_existing=False)
            print(f"Import results: {results['successful_imports']} items created, {results['skipped_items']} skipped, {len(results['errors'])} errors")
        else:
            print("⚠️  Sample menu file not found, creating empty database...")
        
        # Get statistics
        stats = db_manager.get_stats()
        print(f"✅ Database initialized successfully!")
        print(f"📊 Categories: {stats.get('categories', 0)}")
        print(f"📊 Menu items: {stats.get('menu_items', 0)}")
        print(f"📊 Ingredients: {stats.get('ingredients', 0)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error initializing database: {str(e)}")
        return False

if __name__ == "__main__":
    init_production_db()
