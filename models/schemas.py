"""Pydantic models for restaurant management system."""

from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class CategoryBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str] = None
    display_order: int = Field(default=0, ge=0)
    is_active: bool = True


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    display_order: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None


class Category(CategoryBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    updated_at: datetime


class MenuItemBase(BaseModel):
    name: str = Field(..., max_length=200)
    description: Optional[str] = None
    price: Decimal = Field(..., gt=0, decimal_places=2)
    category_id: int = Field(..., gt=0)
    is_available: bool = True
    is_vegetarian: bool = False
    is_vegan: bool = False
    is_gluten_free: bool = False
    calories: Optional[int] = Field(None, ge=0)
    prep_time_minutes: Optional[int] = Field(None, ge=0)
    image_url: Optional[str] = Field(None, max_length=500)
    display_order: int = Field(default=0, ge=0)


class MenuItemCreate(MenuItemBase):
    pass


class MenuItemUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    category_id: Optional[int] = Field(None, gt=0)
    is_available: Optional[bool] = None
    is_vegetarian: Optional[bool] = None
    is_vegan: Optional[bool] = None
    is_gluten_free: Optional[bool] = None
    calories: Optional[int] = Field(None, ge=0)
    prep_time_minutes: Optional[int] = Field(None, ge=0)
    image_url: Optional[str] = Field(None, max_length=500)
    display_order: Optional[int] = Field(None, ge=0)


class MenuItem(MenuItemBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    updated_at: datetime
    category: Optional[Category] = None


class IngredientBase(BaseModel):
    name: str = Field(..., max_length=100)
    unit: Optional[str] = Field(None, max_length=20)
    cost_per_unit: Optional[Decimal] = Field(None, ge=0, decimal_places=4)
    supplier: Optional[str] = Field(None, max_length=200)
    is_allergen: bool = False
    allergen_info: Optional[str] = Field(None, max_length=500)


class IngredientCreate(IngredientBase):
    pass


class IngredientUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    unit: Optional[str] = Field(None, max_length=20)
    cost_per_unit: Optional[Decimal] = Field(None, ge=0, decimal_places=4)
    supplier: Optional[str] = Field(None, max_length=200)
    is_allergen: Optional[bool] = None
    allergen_info: Optional[str] = Field(None, max_length=500)


class Ingredient(IngredientBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    updated_at: datetime


class MenuItemIngredientBase(BaseModel):
    menu_item_id: int = Field(..., gt=0)
    ingredient_id: int = Field(..., gt=0)
    quantity: Decimal = Field(..., gt=0, decimal_places=3)
    is_optional: bool = False


class MenuItemIngredientCreate(MenuItemIngredientBase):
    pass


class MenuItemIngredient(MenuItemIngredientBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    ingredient: Optional[Ingredient] = None


class NutritionInfoBase(BaseModel):
    menu_item_id: int = Field(..., gt=0)
    calories: Optional[int] = Field(None, ge=0)
    protein_g: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    carbs_g: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    fat_g: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    fiber_g: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    sugar_g: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    sodium_mg: Optional[Decimal] = Field(None, ge=0, decimal_places=2)


class NutritionInfoCreate(NutritionInfoBase):
    pass


class NutritionInfoUpdate(BaseModel):
    calories: Optional[int] = Field(None, ge=0)
    protein_g: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    carbs_g: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    fat_g: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    fiber_g: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    sugar_g: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    sodium_mg: Optional[Decimal] = Field(None, ge=0, decimal_places=2)


class NutritionInfo(NutritionInfoBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    updated_at: datetime


# Response models for API
class MenuItemWithDetails(MenuItem):
    ingredients: List[MenuItemIngredient] = []
    nutrition: Optional[NutritionInfo] = None


class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None


class PaginatedResponse(BaseModel):
    success: bool
    message: str
    data: List[dict]
    total: int
    page: int
    page_size: int
    total_pages: int
