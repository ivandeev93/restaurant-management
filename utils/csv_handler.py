"""CSV import/export utilities for restaurant menu data."""

import csv
import os
from decimal import Decimal, InvalidOperation
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import logging

from database.db_manager import DatabaseManager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CSVHandler:
    """Handles CSV import/export operations for restaurant menu data."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def import_menu_from_csv(self, csv_file_path: str, 
                           skip_duplicates: bool = True,
                           update_existing: bool = False) -> Dict[str, Any]:
        """
        Import menu items from CSV file.
        
        Args:
            csv_file_path: Path to the CSV file
            skip_duplicates: If True, skip items that already exist
            update_existing: If True, update existing items with new data
            
        Returns:
            Dictionary with import results
        """
        if not os.path.exists(csv_file_path):
            raise FileNotFoundError(f"CSV file not found: {csv_file_path}")
        
        results = {
            'total_rows': 0,
            'successful_imports': 0,
            'skipped_items': 0,
            'updated_items': 0,
            'errors': []
        }
        
        try:
            with open(csv_file_path, 'r', newline='', encoding='utf-8') as csvfile:
                # Detect delimiter
                sample = csvfile.read(1024)
                csvfile.seek(0)
                sniffer = csv.Sniffer()
                delimiter = sniffer.sniff(sample).delimiter
                
                reader = csv.DictReader(csvfile, delimiter=delimiter)
                
                for row_num, row in enumerate(reader, start=2):  # Start at 2 because header is row 1
                    results['total_rows'] += 1
                    
                    try:
                        # Clean and validate row data
                        cleaned_row = self._clean_csv_row(row)
                        
                        # Check if item already exists
                        existing_item = self._find_existing_menu_item(cleaned_row['name'])
                        
                        if existing_item:
                            if update_existing:
                                success = self._update_menu_item_from_csv(existing_item['id'], cleaned_row)
                                if success:
                                    results['updated_items'] += 1
                                    logger.info(f"Updated menu item: {cleaned_row['name']}")
                                else:
                                    results['errors'].append({
                                        'row': row_num,
                                        'name': cleaned_row['name'],
                                        'error': 'Failed to update existing item'
                                    })
                            else:
                                results['skipped_items'] += 1
                                logger.info(f"Skipped existing menu item: {cleaned_row['name']}")
                        else:
                            # Create new menu item
                            success = self._create_menu_item_from_csv(cleaned_row)
                            if success:
                                results['successful_imports'] += 1
                                logger.info(f"Created menu item: {cleaned_row['name']}")
                            else:
                                results['errors'].append({
                                    'row': row_num,
                                    'name': cleaned_row['name'],
                                    'error': 'Failed to create new item'
                                })
                    
                    except Exception as e:
                        results['errors'].append({
                            'row': row_num,
                            'name': row.get('name', 'Unknown'),
                            'error': str(e)
                        })
                        logger.error(f"Error processing row {row_num}: {e}")
        
        except Exception as e:
            logger.error(f"Error reading CSV file: {e}")
            raise
        
        return results
    
    def export_menu_to_csv(self, csv_file_path: str, 
                          category_id: Optional[int] = None,
                          available_only: bool = True) -> Dict[str, Any]:
        """
        Export menu items to CSV file.
        
        Args:
            csv_file_path: Path where CSV file should be saved
            category_id: Optional category filter
            available_only: If True, only export available items
            
        Returns:
            Dictionary with export results
        """
        try:
            # Get menu items
            menu_items, total = self.db.get_menu_items(
                category_id=category_id,
                available_only=available_only,
                page=1,
                page_size=10000  # Get all items
            )
            
            if not menu_items:
                return {
                    'success': False,
                    'message': 'No menu items found to export',
                    'exported_count': 0
                }
            
            # Define CSV headers
            headers = [
                'name', 'description', 'price', 'category', 'is_available',
                'is_vegetarian', 'is_vegan', 'is_gluten_free', 'calories',
                'prep_time_minutes', 'display_order', 'created_at', 'updated_at'
            ]
            
            # Write to CSV
            with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=headers)
                writer.writeheader()
                
                for item in menu_items:
                    # Format the row for CSV
                    csv_row = {
                        'name': item['name'],
                        'description': item['description'] or '',
                        'price': str(item['price']),
                        'category': item['category_name'],
                        'is_available': item['is_available'],
                        'is_vegetarian': item['is_vegetarian'],
                        'is_vegan': item['is_vegan'],
                        'is_gluten_free': item['is_gluten_free'],
                        'calories': item['calories'] or '',
                        'prep_time_minutes': item['prep_time_minutes'] or '',
                        'display_order': item['display_order'],
                        'created_at': item['created_at'],
                        'updated_at': item['updated_at']
                    }
                    writer.writerow(csv_row)
            
            return {
                'success': True,
                'message': f'Successfully exported {len(menu_items)} menu items to {csv_file_path}',
                'exported_count': len(menu_items)
            }
        
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            return {
                'success': False,
                'message': f'Export failed: {str(e)}',
                'exported_count': 0
            }
    
    def _clean_csv_row(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Clean and validate CSV row data."""
        cleaned = {}
        
        # Required fields
        cleaned['name'] = row['name'].strip()
        if not cleaned['name']:
            raise ValueError("Name cannot be empty")
        
        # Price validation
        try:
            cleaned['price'] = Decimal(str(row['price']).strip())
            if cleaned['price'] <= 0:
                raise ValueError("Price must be positive")
        except (InvalidOperation, ValueError) as e:
            raise ValueError(f"Invalid price: {row['price']}")
        
        # Optional fields with defaults
        cleaned['description'] = row.get('description', '').strip() or None
        
        # Category handling
        category_name = row.get('category', '').strip()
        if not category_name:
            raise ValueError("Category is required")
        
        category = self.db.get_category_by_name(category_name)
        if not category:
            raise ValueError(f"Category '{category_name}' not found in database")
        
        cleaned['category_id'] = category['id']
        
        # Boolean fields
        bool_fields = ['is_available', 'is_vegetarian', 'is_vegan', 'is_gluten_free']
        for field in bool_fields:
            value = row.get(field, 'TRUE').strip().upper()
            cleaned[field] = value in ('TRUE', '1', 'YES', 'Y')
        
        # Integer fields
        int_fields = ['calories', 'prep_time_minutes', 'display_order']
        for field in int_fields:
            value = row.get(field, '').strip()
            if value:
                try:
                    cleaned[field] = int(value)
                except ValueError:
                    if field in ['calories', 'prep_time_minutes']:
                        cleaned[field] = None  # Optional fields
                    else:
                        cleaned[field] = 0  # Default for display_order
            else:
                cleaned[field] = None if field in ['calories', 'prep_time_minutes'] else 0
        
        # Image URL
        cleaned['image_url'] = row.get('image_url', '').strip() or None
        
        return cleaned
    
    def _find_existing_menu_item(self, name: str) -> Optional[Dict[str, Any]]:
        """Find existing menu item by name."""
        with self.db.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM menu_items WHERE name = ?", (name,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def _create_menu_item_from_csv(self, item_data: Dict[str, Any]) -> bool:
        """Create a new menu item from CSV data."""
        try:
            self.db.create_menu_item(**item_data)
            return True
        except Exception as e:
            logger.error(f"Failed to create menu item {item_data['name']}: {e}")
            return False
    
    def _update_menu_item_from_csv(self, item_id: int, item_data: Dict[str, Any]) -> bool:
        """Update existing menu item from CSV data."""
        try:
            # Remove fields that shouldn't be updated via CSV
            update_data = {k: v for k, v in item_data.items() if k != 'category_id'}
            return self.db.update_menu_item(item_id, **update_data)
        except Exception as e:
            logger.error(f"Failed to update menu item {item_data['name']}: {e}")
            return False
    
    def create_sample_csv_template(self, output_path: str) -> str:
        """Create a sample CSV template with headers and example data."""
        headers = [
            'name', 'description', 'price', 'category', 'is_available',
            'is_vegetarian', 'is_vegan', 'is_gluten_free', 'calories',
            'prep_time_minutes', 'display_order', 'image_url'
        ]
        
        sample_data = [
            {
                'name': 'Sample Dish',
                'description': 'A delicious sample dish for demonstration',
                'price': '15.99',
                'category': 'Main Courses',
                'is_available': 'TRUE',
                'is_vegetarian': 'FALSE',
                'is_vegan': 'FALSE',
                'is_gluten_free': 'FALSE',
                'calories': '450',
                'prep_time_minutes': '20',
                'display_order': '0',
                'image_url': ''
            }
        ]
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=headers)
            writer.writeheader()
            writer.writerows(sample_data)
        
        return f"Sample CSV template created at: {output_path}"
    
    def validate_csv_file(self, csv_file_path: str) -> Dict[str, Any]:
        """Validate CSV file format and data before import."""
        if not os.path.exists(csv_file_path):
            return {
                'valid': False,
                'errors': [f"File not found: {csv_file_path}"]
            }
        
        required_headers = ['name', 'price', 'category']
        errors = []
        warnings = []
        
        try:
            with open(csv_file_path, 'r', newline='', encoding='utf-8') as csvfile:
                # Detect delimiter
                sample = csvfile.read(1024)
                csvfile.seek(0)
                sniffer = csv.Sniffer()
                delimiter = sniffer.sniff(sample).delimiter
                
                reader = csv.DictReader(csvfile, delimiter=delimiter)
                headers = reader.fieldnames
                
                # Check required headers
                missing_headers = [h for h in required_headers if h not in headers]
                if missing_headers:
                    errors.append(f"Missing required headers: {missing_headers}")
                
                # Validate a few rows
                row_count = 0
                for row_num, row in enumerate(reader, start=2):
                    if row_count >= 5:  # Only validate first 5 rows
                        break
                    row_count += 1
                    
                    # Validate name
                    if not row.get('name', '').strip():
                        errors.append(f"Row {row_num}: Name cannot be empty")
                    
                    # Validate price
                    try:
                        price = Decimal(str(row.get('price', '')).strip())
                        if price <= 0:
                            errors.append(f"Row {row_num}: Price must be positive")
                    except (InvalidOperation, ValueError):
                        errors.append(f"Row {row_num}: Invalid price format")
                    
                    # Validate category
                    category_name = row.get('category', '').strip()
                    if category_name:
                        category = self.db.get_category_by_name(category_name)
                        if not category:
                            warnings.append(f"Row {row_num}: Category '{category_name}' not found in database")
        
        except Exception as e:
            errors.append(f"Error reading CSV file: {str(e)}")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings,
            'headers_found': headers if 'headers' in locals() else []
        }
    
    def export_categories_to_csv(self, csv_file_path: str) -> Dict[str, Any]:
        """Export categories to CSV file."""
        try:
            categories = self.db.get_categories(active_only=False)
            
            if not categories:
                return {
                    'success': False,
                    'message': 'No categories found to export',
                    'exported_count': 0
                }
            
            headers = ['id', 'name', 'description', 'display_order', 'is_active', 'created_at', 'updated_at']
            
            with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=headers)
                writer.writeheader()
                
                for category in categories:
                    # Format the row for CSV
                    csv_row = {
                        'id': category['id'],
                        'name': category['name'],
                        'description': category['description'] or '',
                        'display_order': category['display_order'],
                        'is_active': category['is_active'],
                        'created_at': category['created_at'],
                        'updated_at': category['updated_at']
                    }
                    writer.writerow(csv_row)
            
            return {
                'success': True,
                'message': f'Successfully exported {len(categories)} categories to {csv_file_path}',
                'exported_count': len(categories)
            }
        
        except Exception as e:
            logger.error(f"Error exporting categories to CSV: {e}")
            return {
                'success': False,
                'message': f'Export failed: {str(e)}',
                'exported_count': 0
            }
    
    def import_categories_from_csv(self, csv_file_path: str) -> Dict[str, Any]:
        """Import categories from CSV file."""
        if not os.path.exists(csv_file_path):
            raise FileNotFoundError(f"CSV file not found: {csv_file_path}")
        
        results = {
            'total_rows': 0,
            'successful_imports': 0,
            'skipped_items': 0,
            'errors': []
        }
        
        try:
            with open(csv_file_path, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                
                for row_num, row in enumerate(reader, start=2):
                    results['total_rows'] += 1
                    
                    try:
                        name = row['name'].strip()
                        if not name:
                            raise ValueError("Name cannot be empty")
                        
                        # Check if category already exists
                        existing_category = self.db.get_category_by_name(name)
                        if existing_category:
                            results['skipped_items'] += 1
                            continue
                        
                        # Create new category
                        description = row.get('description', '').strip() or None
                        display_order = int(row.get('display_order', 0))
                        is_active = row.get('is_active', 'TRUE').upper() in ('TRUE', '1', 'YES', 'Y')
                        
                        self.db.create_category(
                            name=name,
                            description=description,
                            display_order=display_order,
                            is_active=is_active
                        )
                        
                        results['successful_imports'] += 1
                        logger.info(f"Created category: {name}")
                    
                    except Exception as e:
                        results['errors'].append({
                            'row': row_num,
                            'name': row.get('name', 'Unknown'),
                            'error': str(e)
                        })
                        logger.error(f"Error processing category row {row_num}: {e}")
        
        except Exception as e:
            logger.error(f"Error reading categories CSV file: {e}")
            raise
        
        return results


def create_csv_importer(db_path: str = "restaurant.db") -> CSVHandler:
    """Factory function to create a CSV handler with database connection."""
    db_manager = DatabaseManager(db_path)
    return CSVHandler(db_manager)


# Convenience functions for direct usage
def import_menu_csv(csv_file_path: str, db_path: str = "restaurant.db") -> Dict[str, Any]:
    """Convenience function to import menu from CSV."""
    handler = create_csv_importer(db_path)
    return handler.import_menu_from_csv(csv_file_path)


def export_menu_csv(csv_file_path: str, db_path: str = "restaurant.db", 
                   category_id: Optional[int] = None) -> Dict[str, Any]:
    """Convenience function to export menu to CSV."""
    handler = create_csv_importer(db_path)
    return handler.export_menu_to_csv(csv_file_path, category_id)
