"""FastAPI REST API for restaurant management system."""

import os
import sys
from decimal import Decimal
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Query, UploadFile, File, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import DatabaseManager
from models.schemas import (
    Category, CategoryCreate, CategoryUpdate,
    MenuItem, MenuItemCreate, MenuItemUpdate, MenuItemWithDetails,
    Ingredient, IngredientCreate, IngredientUpdate,
    APIResponse, PaginatedResponse
)
from utils.csv_handler import CSVHandler

# Initialize FastAPI app
app = FastAPI(
    title="Restaurant Management API",
    description="A comprehensive API for managing restaurant menus, categories, and ingredients",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database and CSV handler
db_manager = DatabaseManager("restaurant.db")
csv_handler = CSVHandler(db_manager)

# Mount static files
frontend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")


# Frontend route
@app.get("/app", response_class=HTMLResponse)
async def frontend_app():
    """Serve the frontend application."""
    try:
        frontend_index = os.path.join(frontend_path, "index.html")
        if os.path.exists(frontend_index):
            with open(frontend_index, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            return "<h1>Frontend not found</h1><p>The frontend files are not available.</p>"
    except Exception as e:
        return f"<h1>Error loading frontend</h1><p>{str(e)}</p>"


# Health check endpoint
@app.get("/")
async def health_check():
    """Health check endpoint."""
    return {
        "message": "Restaurant Management API is running",
        "version": "1.0.0",
        "status": "healthy",
        "frontend": "/app",
        "endpoints": {
            "documentation": "/docs",
            "categories": "/categories",
            "menu_items": "/menu-items",
            "ingredients": "/ingredients"
        }
    }


# Category endpoints
@app.get("/categories", response_model=List[Category])
async def get_categories(active_only: bool = Query(True, description="Filter by active categories only")):
    """Get all categories."""
    try:
        categories = db_manager.get_categories(active_only=active_only)
        return categories
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/categories/{category_id}", response_model=Category)
async def get_category(category_id: int):
    """Get a specific category by ID."""
    try:
        category = db_manager.get_category_by_id(category_id)
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")
        return category
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/categories", response_model=APIResponse)
async def create_category(category: CategoryCreate):
    """Create a new category."""
    try:
        # Check if category with same name already exists
        existing = db_manager.get_category_by_name(category.name)
        if existing:
            raise HTTPException(status_code=400, detail="Category with this name already exists")
        
        category_id = db_manager.create_category(
            name=category.name,
            description=category.description,
            display_order=category.display_order,
            is_active=category.is_active
        )
        
        return APIResponse(
            success=True,
            message=f"Category '{category.name}' created successfully",
            data={"category_id": category_id}
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/categories/{category_id}", response_model=APIResponse)
async def update_category(category_id: int, category: CategoryUpdate):
    """Update an existing category."""
    try:
        # Check if category exists
        existing = db_manager.get_category_by_id(category_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Category not found")
        
        # Update only provided fields
        update_data = category.model_dump(exclude_unset=True)
        if not update_data:
            raise HTTPException(status_code=400, detail="No fields provided to update")
        
        success = db_manager.update_category(category_id, **update_data)
        if success:
            return APIResponse(
                success=True,
                message=f"Category updated successfully"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to update category")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/categories/{category_id}", response_model=APIResponse)
async def delete_category(category_id: int):
    """Delete (deactivate) a category."""
    try:
        # Check if category exists
        existing = db_manager.get_category_by_id(category_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Category not found")
        
        success = db_manager.delete_category(category_id)
        if success:
            return APIResponse(
                success=True,
                message="Category deactivated successfully"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to deactivate category")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Menu item endpoints
@app.get("/menu-items", response_model=PaginatedResponse)
async def get_menu_items(
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    available_only: bool = Query(True, description="Show only available items"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search in name and description")
):
    """Get menu items with optional filtering and pagination."""
    try:
        if search:
            # Perform search
            items = db_manager.search_menu_items(search)
            total = len(items)
            
            # Apply pagination to search results
            start_idx = (page - 1) * page_size
            end_idx = start_idx + page_size
            items = items[start_idx:end_idx]
        else:
            # Regular filtered query
            items, total = db_manager.get_menu_items(
                category_id=category_id,
                available_only=available_only,
                page=page,
                page_size=page_size
            )
        
        total_pages = (total + page_size - 1) // page_size
        
        return PaginatedResponse(
            success=True,
            message=f"Retrieved {len(items)} menu items",
            data=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/menu-items/{item_id}", response_model=MenuItem)
async def get_menu_item(item_id: int):
    """Get a specific menu item by ID."""
    try:
        item = db_manager.get_menu_item_by_id(item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Menu item not found")
        return item
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/menu-items", response_model=APIResponse)
async def create_menu_item(item: MenuItemCreate):
    """Create a new menu item."""
    try:
        # Check if category exists
        category = db_manager.get_category_by_id(item.category_id)
        if not category:
            raise HTTPException(status_code=400, detail="Category not found")
        
        item_id = db_manager.create_menu_item(
            name=item.name,
            description=item.description,
            price=item.price,
            category_id=item.category_id,
            is_available=item.is_available,
            is_vegetarian=item.is_vegetarian,
            is_vegan=item.is_vegan,
            is_gluten_free=item.is_gluten_free,
            calories=item.calories,
            prep_time_minutes=item.prep_time_minutes,
            image_url=item.image_url,
            display_order=item.display_order
        )
        
        return APIResponse(
            success=True,
            message=f"Menu item '{item.name}' created successfully",
            data={"item_id": item_id}
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/menu-items/{item_id}", response_model=APIResponse)
async def update_menu_item(item_id: int, item: MenuItemUpdate):
    """Update an existing menu item."""
    try:
        # Check if menu item exists
        existing = db_manager.get_menu_item_by_id(item_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Menu item not found")
        
        # If updating category, check if new category exists
        update_data = item.model_dump(exclude_unset=True)
        if 'category_id' in update_data:
            category = db_manager.get_category_by_id(update_data['category_id'])
            if not category:
                raise HTTPException(status_code=400, detail="Category not found")
        
        if not update_data:
            raise HTTPException(status_code=400, detail="No fields provided to update")
        
        success = db_manager.update_menu_item(item_id, **update_data)
        if success:
            return APIResponse(
                success=True,
                message="Menu item updated successfully"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to update menu item")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/menu-items/{item_id}", response_model=APIResponse)
async def delete_menu_item(item_id: int, hard_delete: bool = Query(False, description="Permanently delete item")):
    """Delete (or deactivate) a menu item."""
    try:
        # Check if menu item exists
        existing = db_manager.get_menu_item_by_id(item_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Menu item not found")
        
        success = db_manager.delete_menu_item(item_id, hard_delete=hard_delete)
        if success:
            action = "deleted" if hard_delete else "deactivated"
            return APIResponse(
                success=True,
                message=f"Menu item {action} successfully"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to delete menu item")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Dietary restrictions endpoint
@app.get("/menu-items/dietary", response_model=List[MenuItem])
async def get_menu_items_by_dietary_restrictions(
    vegetarian: bool = Query(False, description="Filter vegetarian items"),
    vegan: bool = Query(False, description="Filter vegan items"),
    gluten_free: bool = Query(False, description="Filter gluten-free items")
):
    """Get menu items filtered by dietary restrictions."""
    try:
        items = db_manager.get_menu_items_by_dietary_restrictions(
            vegetarian=vegetarian,
            vegan=vegan,
            gluten_free=gluten_free
        )
        return items
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Ingredient endpoints
@app.get("/ingredients", response_model=List[Ingredient])
async def get_ingredients():
    """Get all ingredients."""
    try:
        ingredients = db_manager.get_ingredients()
        return ingredients
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/ingredients/{ingredient_id}", response_model=Ingredient)
async def get_ingredient(ingredient_id: int):
    """Get a specific ingredient by ID."""
    try:
        ingredient = db_manager.get_ingredient_by_id(ingredient_id)
        if not ingredient:
            raise HTTPException(status_code=404, detail="Ingredient not found")
        return ingredient
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingredients", response_model=APIResponse)
async def create_ingredient(ingredient: IngredientCreate):
    """Create a new ingredient."""
    try:
        ingredient_id = db_manager.create_ingredient(
            name=ingredient.name,
            unit=ingredient.unit,
            cost_per_unit=ingredient.cost_per_unit,
            supplier=ingredient.supplier,
            is_allergen=ingredient.is_allergen,
            allergen_info=ingredient.allergen_info
        )
        
        return APIResponse(
            success=True,
            message=f"Ingredient '{ingredient.name}' created successfully",
            data={"ingredient_id": ingredient_id}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# CSV import/export endpoints
@app.post("/menu-items/import-csv", response_model=APIResponse)
async def import_menu_from_csv(
    file: UploadFile = File(...),
    update_existing: bool = Query(False, description="Update existing items")
):
    """Import menu items from uploaded CSV file."""
    try:
        # Validate file type
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="File must be a CSV file")
        
        # Save uploaded file temporarily
        temp_file_path = f"temp_{file.filename}"
        with open(temp_file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        try:
            # Import from CSV
            results = csv_handler.import_menu_from_csv(
                temp_file_path, 
                update_existing=update_existing
            )
            
            message = f"Import completed: {results['successful_imports']} created, " \
                     f"{results['updated_items']} updated, {results['skipped_items']} skipped"
            
            if results['errors']:
                message += f", {len(results['errors'])} errors"
            
            return APIResponse(
                success=len(results['errors']) == 0,
                message=message,
                data=results
            )
        
        finally:
            # Clean up temp file
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/menu-items/export-csv")
async def export_menu_to_csv(
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    available_only: bool = Query(True, description="Export only available items")
):
    """Export menu items to CSV file."""
    try:
        output_file = f"menu_export_{category_id or 'all'}_{int(available_only)}.csv"
        
        results = csv_handler.export_menu_to_csv(
            output_file,
            category_id=category_id,
            available_only=available_only
        )
        
        if results['success']:
            return FileResponse(
                path=output_file,
                filename=output_file,
                media_type='text/csv'
            )
        else:
            raise HTTPException(status_code=500, detail=results['message'])
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Statistics and analytics endpoints
@app.get("/stats", response_model=Dict[str, Any])
async def get_database_stats():
    """Get database statistics."""
    try:
        stats = db_manager.get_database_stats()
        return {
            "success": True,
            "message": "Statistics retrieved successfully",
            "data": stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/menu-items/by-category/{category_id}", response_model=List[MenuItem])
async def get_menu_items_by_category(category_id: int, available_only: bool = Query(True)):
    """Get all menu items for a specific category."""
    try:
        # Check if category exists
        category = db_manager.get_category_by_id(category_id)
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")
        
        items, _ = db_manager.get_menu_items(
            category_id=category_id,
            available_only=available_only,
            page=1,
            page_size=1000
        )
        return items
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Search endpoint
@app.get("/search", response_model=List[MenuItem])
async def search_menu_items(
    q: str = Query(..., description="Search term"),
    min_length: int = Query(2, description="Minimum search term length")
):
    """Search menu items by name or description."""
    try:
        if len(q) < min_length:
            raise HTTPException(
                status_code=400, 
                detail=f"Search term must be at least {min_length} characters long"
            )
        
        items = db_manager.search_menu_items(q)
        return items
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "success": False,
            "message": "Resource not found",
            "detail": str(exc.detail) if hasattr(exc, 'detail') else "Not found"
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error",
            "detail": "An unexpected error occurred"
        }
    )


if __name__ == "__main__":
    # Run the server
    print("Starting Restaurant Management API...")
    print("API Documentation available at: http://localhost:8000/docs")
    print("Alternative docs at: http://localhost:8000/redoc")
    
    uvicorn.run(
        "main:app",
        host="localhost",
        port=8000,
        reload=True,
        log_level="info"
    )
