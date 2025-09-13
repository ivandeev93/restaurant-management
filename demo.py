"""Demo script showing restaurant management system functionality."""

import os
import sys
from decimal import Decimal

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DatabaseManager
from utils.csv_handler import CSVHandler


def run_demo():
    """Run a demonstration of the restaurant management system."""
    print("=" * 60)
    print("RESTAURANT MANAGEMENT SYSTEM DEMO")
    print("=" * 60)
    
    # Initialize database manager
    print("\n1. Initializing database...")
    db = DatabaseManager("demo_restaurant.db")
    csv_handler = CSVHandler(db)
    
    # Show initial statistics
    stats = db.get_database_stats()
    print(f"Initial state - Categories: {stats['active_categories']}, Menu Items: {stats['available_menu_items']}")
    
    # Import sample data from CSV
    print("\n2. Importing sample menu from CSV...")
    sample_csv_path = os.path.join("data", "sample_menu.csv")
    if os.path.exists(sample_csv_path):
        results = csv_handler.import_menu_from_csv(sample_csv_path)
        print(f"Import completed: {results['successful_imports']} items imported")
        
        if results['errors']:
            print(f"Errors: {len(results['errors'])}")
            for error in results['errors'][:3]:
                print(f"  - Row {error['row']}: {error['error']}")
    else:
        print("Sample CSV file not found, creating some sample data manually...")
        
        # Create some sample menu items manually
        categories = db.get_categories()
        if categories:
            appetizers_cat = next((c for c in categories if 'Appetizer' in c['name']), categories[0])
            
            # Create sample menu items
            sample_items = [
                {
                    "name": "Demo Appetizer",
                    "description": "A delicious sample appetizer",
                    "price": Decimal("12.99"),
                    "category_id": appetizers_cat['id'],
                    "is_vegetarian": True,
                    "calories": 250
                },
                {
                    "name": "Demo Main Course",
                    "description": "A hearty main course",
                    "price": Decimal("24.99"),
                    "category_id": appetizers_cat['id'],
                    "is_gluten_free": True,
                    "calories": 580
                }
            ]
            
            for item in sample_items:
                item_id = db.create_menu_item(**item)
                print(f"Created: {item['name']} (ID: {item_id})")
    
    # Show updated statistics
    print("\n3. Updated database statistics:")
    stats = db.get_database_stats()
    for key, value in stats.items():
        print(f"  {key.replace('_', ' ').title()}: {value}")
    
    # Display categories
    print("\n4. Available categories:")
    categories = db.get_categories()
    for cat in categories:
        print(f"  {cat['id']}: {cat['name']} - {cat['description']}")
    
    # Display some menu items
    print("\n5. Sample menu items:")
    items, total = db.get_menu_items(page=1, page_size=5)
    print(f"  Showing 5 of {total} total items:")
    print("  " + "-" * 70)
    for item in items:
        dietary_info = []
        if item['is_vegetarian']:
            dietary_info.append("Vegetarian")
        if item['is_vegan']:
            dietary_info.append("Vegan")
        if item['is_gluten_free']:
            dietary_info.append("Gluten-Free")
        
        dietary_str = f" ({', '.join(dietary_info)})" if dietary_info else ""
        print(f"  {item['name']} - ${item['price']:.2f}{dietary_str}")
        if item['description']:
            print(f"    {item['description']}")
    
    # Search demonstration
    print("\n6. Search functionality demo:")
    search_terms = ["salmon", "chicken", "vegetarian"]
    for term in search_terms:
        results = db.search_menu_items(term)
        print(f"  Search '{term}': {len(results)} results found")
        for result in results[:2]:  # Show first 2 results
            print(f"    - {result['name']} (${result['price']:.2f})")
    
    # Dietary restrictions demo
    print("\n7. Dietary restrictions filtering:")
    vegetarian_items = db.get_menu_items_by_dietary_restrictions(vegetarian=True)
    vegan_items = db.get_menu_items_by_dietary_restrictions(vegan=True)
    gluten_free_items = db.get_menu_items_by_dietary_restrictions(gluten_free=True)
    
    print(f"  Vegetarian items: {len(vegetarian_items)}")
    print(f"  Vegan items: {len(vegan_items)}")
    print(f"  Gluten-free items: {len(gluten_free_items)}")
    
    # Export demo
    print("\n8. CSV export demo:")
    export_file = "demo_export.csv"
    export_results = csv_handler.export_menu_to_csv(export_file)
    if export_results['success']:
        print(f"  Exported {export_results['exported_count']} items to {export_file}")
    else:
        print(f"  Export failed: {export_results['message']}")
    
    # API server information
    print("\n9. API Server Information:")
    print("  To start the API server, run:")
    print("    python cli.py server")
    print("  Then visit:")
    print("    http://localhost:8000/docs (API Documentation)")
    print("    http://localhost:8000 (Health Check)")
    
    print("\n" + "=" * 60)
    print("DEMO COMPLETED!")
    print("=" * 60)
    print("\nNext steps:")
    print("- Run 'python cli.py server' to start the API")
    print("- Visit http://localhost:8000/docs to explore the API")
    print("- Use 'python cli.py --help' to see all CLI options")
    print("- Import your own menu data with 'python cli.py import your_menu.csv'")
    
    # Clean up demo database
    cleanup = input("\nDelete demo database? (y/n): ")
    if cleanup.lower().startswith('y'):
        try:
            if os.path.exists("demo_restaurant.db"):
                os.remove("demo_restaurant.db")
                print("Demo database deleted")
            if os.path.exists("demo_export.csv"):
                os.remove("demo_export.csv")
                print("Demo export file deleted")
        except Exception as e:
            print(f"Error during cleanup: {e}")


if __name__ == "__main__":
    try:
        run_demo()
    except KeyboardInterrupt:
        print("\nDemo interrupted by user")
    except Exception as e:
        print(f"Demo error: {e}")
        import traceback
        traceback.print_exc()
