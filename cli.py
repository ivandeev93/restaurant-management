"""Command line interface for restaurant management system."""

import os
import sys
import argparse
from decimal import Decimal
from typing import Dict, Any

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DatabaseManager
from utils.csv_handler import CSVHandler


def initialize_database():
    """Initialize the database with sample data."""
    print("Initializing restaurant database...")
    
    # Create database manager
    db = DatabaseManager("restaurant.db")
    csv_handler = CSVHandler(db)
    
    # Check if we have sample data to import
    sample_csv_path = os.path.join("data", "sample_menu.csv")
    if os.path.exists(sample_csv_path):
        print(f"Importing sample menu from {sample_csv_path}...")
        results = csv_handler.import_menu_from_csv(sample_csv_path)
        print(f"Import results: {results['successful_imports']} items created, "
              f"{results['skipped_items']} skipped, {len(results['errors'])} errors")
        
        if results['errors']:
            print("Errors encountered:")
            for error in results['errors'][:5]:  # Show first 5 errors
                print(f"  Row {error['row']}: {error['error']}")
    
    # Print database statistics
    stats = db.get_database_stats()
    print(f"\nDatabase initialized successfully!")
    print(f"Categories: {stats['active_categories']}")
    print(f"Menu items: {stats['available_menu_items']}")
    print(f"Ingredients: {stats['total_ingredients']}")


def list_menu_items(category: str = None, available_only: bool = True):
    """List menu items, optionally filtered by category."""
    db = DatabaseManager("restaurant.db")
    
    category_id = None
    if category:
        cat = db.get_category_by_name(category)
        if not cat:
            print(f"Category '{category}' not found")
            return
        category_id = cat['id']
    
    items, total = db.get_menu_items(
        category_id=category_id,
        available_only=available_only,
        page=1,
        page_size=100
    )
    
    print(f"\nFound {total} menu items:")
    print("-" * 80)
    print(f"{'ID':<3} {'Name':<25} {'Category':<15} {'Price':<8} {'Available':<9}")
    print("-" * 80)
    
    for item in items:
        available_status = "Yes" if item['is_available'] else "No"
        price_str = f"${item['price']:.2f}"
        category_name = item['category_name'][:14] if len(item['category_name']) > 14 else item['category_name']
        name = item['name'][:24] if len(item['name']) > 24 else item['name']
        
        print(f"{item['id']:<3} {name:<25} {category_name:<15} {price_str:<8} {available_status:<9}")


def list_categories():
    """List all categories."""
    db = DatabaseManager("restaurant.db")
    categories = db.get_categories(active_only=False)
    
    print(f"\nFound {len(categories)} categories:")
    print("-" * 60)
    print(f"{'ID':<3} {'Name':<20} {'Items':<6} {'Active':<6}")
    print("-" * 60)
    
    for category in categories:
        # Count items in category
        items, count = db.get_menu_items(category_id=category['id'], page=1, page_size=1)
        active_status = "Yes" if category['is_active'] else "No"
        name = category['name'][:19] if len(category['name']) > 19 else category['name']
        
        print(f"{category['id']:<3} {name:<20} {count:<6} {active_status:<6}")


def search_menu(search_term: str):
    """Search menu items by name or description."""
    db = DatabaseManager("restaurant.db")
    items = db.search_menu_items(search_term)
    
    print(f"\nSearch results for '{search_term}' ({len(items)} items found):")
    if items:
        print("-" * 80)
        print(f"{'ID':<3} {'Name':<30} {'Category':<15} {'Price':<8}")
        print("-" * 80)
        
        for item in items:
            price_str = f"${item['price']:.2f}"
            category_name = item['category_name'][:14] if len(item['category_name']) > 14 else item['category_name']
            name = item['name'][:29] if len(item['name']) > 29 else item['name']
            
            print(f"{item['id']:<3} {name:<30} {category_name:<15} {price_str:<8}")
    else:
        print("No items found matching your search.")


def import_csv_file(file_path: str, update_existing: bool = False):
    """Import menu items from CSV file."""
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' not found")
        return
    
    db = DatabaseManager("restaurant.db")
    csv_handler = CSVHandler(db)
    
    print(f"Importing menu from {file_path}...")
    
    # Validate first
    validation = csv_handler.validate_csv_file(file_path)
    if not validation['valid']:
        print("CSV validation failed:")
        for error in validation['errors']:
            print(f"  - {error}")
        return
    
    if validation['warnings']:
        print("Warnings:")
        for warning in validation['warnings']:
            print(f"  - {warning}")
        
        response = input("Continue with import? (y/n): ")
        if response.lower() != 'y':
            print("Import cancelled")
            return
    
    # Perform import
    results = csv_handler.import_menu_from_csv(file_path, update_existing=update_existing)
    
    print(f"\nImport completed!")
    print(f"Total rows processed: {results['total_rows']}")
    print(f"Successfully imported: {results['successful_imports']}")
    print(f"Updated items: {results['updated_items']}")
    print(f"Skipped items: {results['skipped_items']}")
    print(f"Errors: {len(results['errors'])}")
    
    if results['errors']:
        print("\nErrors encountered:")
        for error in results['errors'][:10]:  # Show first 10 errors
            print(f"  Row {error['row']} ({error['name']}): {error['error']}")


def export_csv_file(output_path: str, category: str = None, available_only: bool = True):
    """Export menu items to CSV file."""
    db = DatabaseManager("restaurant.db")
    csv_handler = CSVHandler(db)
    
    category_id = None
    if category:
        cat = db.get_category_by_name(category)
        if not cat:
            print(f"Category '{category}' not found")
            return
        category_id = cat['id']
    
    print(f"Exporting menu to {output_path}...")
    results = csv_handler.export_menu_to_csv(
        output_path,
        category_id=category_id,
        available_only=available_only
    )
    
    if results['success']:
        print(f"Export successful: {results['exported_count']} items exported")
    else:
        print(f"Export failed: {results['message']}")


def show_stats():
    """Show database statistics."""
    db = DatabaseManager("restaurant.db")
    stats = db.get_database_stats()
    
    print("\nRestaurant Database Statistics:")
    print("-" * 30)
    print(f"Active categories: {stats['active_categories']}")
    print(f"Available menu items: {stats['available_menu_items']}")
    print(f"Total menu items: {stats['total_menu_items']}")
    print(f"Total ingredients: {stats['total_ingredients']}")


def add_menu_item():
    """Interactive menu item creation."""
    db = DatabaseManager("restaurant.db")
    
    print("Create new menu item:")
    print("-" * 30)
    
    # Show available categories
    categories = db.get_categories()
    print("\nAvailable categories:")
    for cat in categories:
        print(f"  {cat['id']}: {cat['name']}")
    
    try:
        name = input("\nItem name: ").strip()
        if not name:
            print("Error: Name is required")
            return
        
        description = input("Description: ").strip() or None
        
        price_str = input("Price: $").strip()
        try:
            price = Decimal(price_str)
            if price <= 0:
                print("Error: Price must be positive")
                return
        except:
            print("Error: Invalid price format")
            return
        
        category_id_str = input("Category ID: ").strip()
        try:
            category_id = int(category_id_str)
            if not db.get_category_by_id(category_id):
                print("Error: Category not found")
                return
        except:
            print("Error: Invalid category ID")
            return
        
        # Optional fields
        is_vegetarian = input("Vegetarian? (y/n): ").lower().startswith('y')
        is_vegan = input("Vegan? (y/n): ").lower().startswith('y')
        is_gluten_free = input("Gluten-free? (y/n): ").lower().startswith('y')
        
        # Create the item
        item_id = db.create_menu_item(
            name=name,
            description=description,
            price=price,
            category_id=category_id,
            is_vegetarian=is_vegetarian,
            is_vegan=is_vegan,
            is_gluten_free=is_gluten_free
        )
        
        print(f"\nMenu item '{name}' created successfully with ID: {item_id}")
    
    except KeyboardInterrupt:
        print("\nOperation cancelled")
    except Exception as e:
        print(f"Error creating menu item: {e}")


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(description="Restaurant Management System CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Initialize command
    subparsers.add_parser("init", help="Initialize database with sample data")
    
    # List commands
    list_parser = subparsers.add_parser("list", help="List items")
    list_subparsers = list_parser.add_subparsers(dest="list_type")
    
    menu_list_parser = list_subparsers.add_parser("menu", help="List menu items")
    menu_list_parser.add_argument("--category", help="Filter by category name")
    menu_list_parser.add_argument("--all", action="store_true", help="Include unavailable items")
    
    list_subparsers.add_parser("categories", help="List categories")
    
    # Search command
    search_parser = subparsers.add_parser("search", help="Search menu items")
    search_parser.add_argument("term", help="Search term")
    
    # Import/Export commands
    import_parser = subparsers.add_parser("import", help="Import from CSV")
    import_parser.add_argument("file", help="CSV file path")
    import_parser.add_argument("--update", action="store_true", help="Update existing items")
    
    export_parser = subparsers.add_parser("export", help="Export to CSV")
    export_parser.add_argument("file", help="Output CSV file path")
    export_parser.add_argument("--category", help="Filter by category name")
    export_parser.add_argument("--all", action="store_true", help="Include unavailable items")
    
    # Add command
    subparsers.add_parser("add", help="Add new menu item interactively")
    
    # Stats command
    subparsers.add_parser("stats", help="Show database statistics")
    
    # Server command
    server_parser = subparsers.add_parser("server", help="Start API server")
    server_parser.add_argument("--host", default="localhost", help="Host to bind to")
    server_parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        if args.command == "init":
            initialize_database()
        
        elif args.command == "list":
            if args.list_type == "menu":
                list_menu_items(category=args.category, available_only=not args.all)
            elif args.list_type == "categories":
                list_categories()
            else:
                list_parser.print_help()
        
        elif args.command == "search":
            search_menu(args.term)
        
        elif args.command == "import":
            import_csv_file(args.file, update_existing=args.update)
        
        elif args.command == "export":
            export_csv_file(args.file, category=args.category, available_only=not args.all)
        
        elif args.command == "add":
            add_menu_item()
        
        elif args.command == "stats":
            show_stats()
        
        elif args.command == "server":
            print(f"Starting API server on {args.host}:{args.port}...")
            print(f"API docs will be available at: http://{args.host}:{args.port}/docs")
            
            # Import here to avoid startup issues
            import uvicorn
            from api.main import app
            
            uvicorn.run(
                app,
                host=args.host,
                port=args.port,
                reload=True,
                log_level="info"
            )
        
        else:
            parser.print_help()
    
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
