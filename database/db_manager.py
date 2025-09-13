"""Database manager for restaurant management system."""

import sqlite3
import os
from contextlib import contextmanager
from typing import List, Dict, Optional, Any, Tuple
from datetime import datetime
from decimal import Decimal


class DatabaseManager:
    """Handles all database operations for the restaurant management system."""
    
    def __init__(self, db_path: str = "restaurant.db"):
        self.db_path = db_path
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize the database with schema if it doesn't exist."""
        with self.get_connection() as conn:
            # Read and execute schema from SQL file
            schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
            if os.path.exists(schema_path):
                with open(schema_path, 'r', encoding='utf-8') as f:
                    schema_sql = f.read()
                conn.executescript(schema_sql)
            else:
                print(f"Warning: Schema file not found at {schema_path}")
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    # Category operations
    def get_categories(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """Get all categories, optionally filter by active status."""
        with self.get_connection() as conn:
            query = "SELECT * FROM categories"
            params = ()
            if active_only:
                query += " WHERE is_active = ?"
                params = (True,)
            query += " ORDER BY display_order, name"
            
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_category_by_id(self, category_id: int) -> Optional[Dict[str, Any]]:
        """Get a category by its ID."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_category_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a category by its name."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM categories WHERE name = ?", (name,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def create_category(self, name: str, description: str = None, 
                       display_order: int = 0, is_active: bool = True) -> int:
        """Create a new category and return its ID."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO categories (name, description, display_order, is_active, updated_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (name, description, display_order, is_active, datetime.now())
            )
            return cursor.lastrowid
    
    def update_category(self, category_id: int, **kwargs) -> bool:
        """Update a category with the provided fields."""
        if not kwargs:
            return False
        
        # Add updated_at timestamp
        kwargs['updated_at'] = datetime.now()
        
        set_clause = ", ".join([f"{key} = ?" for key in kwargs.keys()])
        query = f"UPDATE categories SET {set_clause} WHERE id = ?"
        values = list(kwargs.values()) + [category_id]
        
        with self.get_connection() as conn:
            cursor = conn.execute(query, values)
            return cursor.rowcount > 0
    
    def delete_category(self, category_id: int) -> bool:
        """Delete a category (soft delete by setting is_active = False)."""
        return self.update_category(category_id, is_active=False)
    
    # Menu item operations
    def get_menu_items(self, category_id: Optional[int] = None, 
                      available_only: bool = True,
                      page: int = 1, page_size: int = 50) -> Tuple[List[Dict[str, Any]], int]:
        """Get menu items with optional filtering and pagination."""
        with self.get_connection() as conn:
            where_clauses = []
            params = []
            
            if available_only:
                where_clauses.append("mi.is_available = ?")
                params.append(True)
            
            if category_id:
                where_clauses.append("mi.category_id = ?")
                params.append(category_id)
            
            where_sql = " WHERE " + " AND ".join(where_clauses) if where_clauses else ""
            
            # Count total items
            count_query = f"""
                SELECT COUNT(*) as total 
                FROM menu_items mi 
                JOIN categories c ON mi.category_id = c.id
                {where_sql}
            """
            cursor = conn.execute(count_query, params)
            total = cursor.fetchone()['total']
            
            # Get paginated results
            offset = (page - 1) * page_size
            query = f"""
                SELECT mi.*, c.name as category_name, c.description as category_description
                FROM menu_items mi 
                JOIN categories c ON mi.category_id = c.id
                {where_sql}
                ORDER BY c.display_order, mi.display_order, mi.name
                LIMIT ? OFFSET ?
            """
            
            cursor = conn.execute(query, params + [page_size, offset])
            items = [dict(row) for row in cursor.fetchall()]
            
            return items, total
    
    def get_menu_item_by_id(self, item_id: int) -> Optional[Dict[str, Any]]:
        """Get a menu item by its ID with category information."""
        with self.get_connection() as conn:
            query = """
                SELECT mi.*, c.name as category_name, c.description as category_description
                FROM menu_items mi 
                JOIN categories c ON mi.category_id = c.id
                WHERE mi.id = ?
            """
            cursor = conn.execute(query, (item_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def create_menu_item(self, name: str, description: str, price: Decimal,
                        category_id: int, **kwargs) -> int:
        """Create a new menu item and return its ID."""
        # Set default values
        defaults = {
            'is_available': True,
            'is_vegetarian': False,
            'is_vegan': False,
            'is_gluten_free': False,
            'display_order': 0,
            'updated_at': datetime.now()
        }
        defaults.update(kwargs)
        
        # Convert Decimal to float for SQLite compatibility
        price_float = float(price) if isinstance(price, Decimal) else price
        
        columns = ['name', 'description', 'price', 'category_id'] + list(defaults.keys())
        values = [name, description, price_float, category_id] + list(defaults.values())
        placeholders = ', '.join(['?' for _ in values])
        
        query = f"""
            INSERT INTO menu_items ({', '.join(columns)})
            VALUES ({placeholders})
        """
        
        with self.get_connection() as conn:
            cursor = conn.execute(query, values)
            return cursor.lastrowid
    
    def update_menu_item(self, item_id: int, **kwargs) -> bool:
        """Update a menu item with the provided fields."""
        if not kwargs:
            return False
        
        # Add updated_at timestamp
        kwargs['updated_at'] = datetime.now()
        
        # Convert Decimal values to float for SQLite compatibility
        for key, value in kwargs.items():
            if isinstance(value, Decimal):
                kwargs[key] = float(value)
        
        set_clause = ", ".join([f"{key} = ?" for key in kwargs.keys()])
        query = f"UPDATE menu_items SET {set_clause} WHERE id = ?"
        values = list(kwargs.values()) + [item_id]
        
        with self.get_connection() as conn:
            cursor = conn.execute(query, values)
            return cursor.rowcount > 0
    
    def delete_menu_item(self, item_id: int, hard_delete: bool = False) -> bool:
        """Delete a menu item (soft delete by default)."""
        if hard_delete:
            with self.get_connection() as conn:
                cursor = conn.execute("DELETE FROM menu_items WHERE id = ?", (item_id,))
                return cursor.rowcount > 0
        else:
            return self.update_menu_item(item_id, is_available=False)
    
    # Ingredient operations
    def get_ingredients(self) -> List[Dict[str, Any]]:
        """Get all ingredients."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM ingredients ORDER BY name")
            return [dict(row) for row in cursor.fetchall()]
    
    def get_ingredient_by_id(self, ingredient_id: int) -> Optional[Dict[str, Any]]:
        """Get an ingredient by its ID."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM ingredients WHERE id = ?", (ingredient_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def create_ingredient(self, name: str, **kwargs) -> int:
        """Create a new ingredient and return its ID."""
        kwargs['updated_at'] = datetime.now()
        columns = ['name'] + list(kwargs.keys())
        values = [name] + list(kwargs.values())
        placeholders = ', '.join(['?' for _ in values])
        
        query = f"""
            INSERT INTO ingredients ({', '.join(columns)})
            VALUES ({placeholders})
        """
        
        with self.get_connection() as conn:
            cursor = conn.execute(query, values)
            return cursor.lastrowid
    
    def search_menu_items(self, search_term: str) -> List[Dict[str, Any]]:
        """Search menu items by name or description."""
        with self.get_connection() as conn:
            query = """
                SELECT mi.*, c.name as category_name
                FROM menu_items mi 
                JOIN categories c ON mi.category_id = c.id
                WHERE (mi.name LIKE ? OR mi.description LIKE ?) 
                AND mi.is_available = ?
                ORDER BY mi.name
            """
            search_pattern = f"%{search_term}%"
            cursor = conn.execute(query, (search_pattern, search_pattern, True))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_menu_items_by_dietary_restrictions(self, vegetarian: bool = False,
                                             vegan: bool = False,
                                             gluten_free: bool = False) -> List[Dict[str, Any]]:
        """Filter menu items by dietary restrictions."""
        with self.get_connection() as conn:
            where_clauses = ["mi.is_available = ?"]
            params = [True]
            
            if vegetarian:
                where_clauses.append("mi.is_vegetarian = ?")
                params.append(True)
            
            if vegan:
                where_clauses.append("mi.is_vegan = ?")
                params.append(True)
            
            if gluten_free:
                where_clauses.append("mi.is_gluten_free = ?")
                params.append(True)
            
            where_sql = " AND ".join(where_clauses)
            
            query = f"""
                SELECT mi.*, c.name as category_name
                FROM menu_items mi 
                JOIN categories c ON mi.category_id = c.id
                WHERE {where_sql}
                ORDER BY c.display_order, mi.display_order, mi.name
            """
            
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_database_stats(self) -> Dict[str, int]:
        """Get basic statistics about the database."""
        with self.get_connection() as conn:
            stats = {}
            
            # Count categories
            cursor = conn.execute("SELECT COUNT(*) as count FROM categories WHERE is_active = ?", (True,))
            stats['active_categories'] = cursor.fetchone()['count']
            
            # Count menu items
            cursor = conn.execute("SELECT COUNT(*) as count FROM menu_items WHERE is_available = ?", (True,))
            stats['available_menu_items'] = cursor.fetchone()['count']
            
            # Count total menu items
            cursor = conn.execute("SELECT COUNT(*) as count FROM menu_items")
            stats['total_menu_items'] = cursor.fetchone()['count']
            
            # Count ingredients
            cursor = conn.execute("SELECT COUNT(*) as count FROM ingredients")
            stats['total_ingredients'] = cursor.fetchone()['count']
            
            return stats
