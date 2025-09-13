/**
 * Menu Management Module
 * Handles menu display, search, filtering, and CRUD operations
 */

class Menu {
    static currentPage = 1;
    static currentFilters = {
        search: '',
        categoryId: '',
        vegetarian: false,
        vegan: false,
        glutenFree: false
    };
    static pageSize = 12;
    static categories = [];

    /**
     * Initialize menu functionality
     */
    static async init() {
        await this.loadCategories();
        this.setupEventListeners();
        await this.loadMenuItems();
    }

    /**
     * Load categories for filters and forms
     */
    static async loadCategories() {
        try {
            this.categories = await api.getCategories();
            this.populateCategoryFilters();
        } catch (error) {
            APIUtils.handleError(error, 'Loading categories');
        }
    }

    /**
     * Populate category filter dropdowns
     */
    static populateCategoryFilters() {
        UI.populateSelect('categoryFilter', this.categories, 'id', 'name', 'All Categories');
        UI.populateSelect('itemCategory', this.categories, 'id', 'name');
        UI.populateSelect('editItemCategory', this.categories, 'id', 'name');
        UI.populateSelect('exportCategoryFilter', this.categories, 'id', 'name', 'All Categories');
    }

    /**
     * Setup event listeners for search and filters
     */
    static setupEventListeners() {
        // Search input
        const searchInput = document.getElementById('menuSearch');
        if (searchInput) {
            const debouncedSearch = APIUtils.debounce(() => {
                this.currentFilters.search = searchInput.value.trim();
                this.currentPage = 1;
                this.loadMenuItems();
            }, 300);
            
            searchInput.addEventListener('input', debouncedSearch);
        }

        // Category filter
        const categoryFilter = document.getElementById('categoryFilter');
        if (categoryFilter) {
            categoryFilter.addEventListener('change', () => {
                this.currentFilters.categoryId = categoryFilter.value;
                this.currentPage = 1;
                this.loadMenuItems();
            });
        }

        // Dietary filters
        const dietaryFilters = ['vegetarianFilter', 'veganFilter', 'glutenFreeFilter'];
        dietaryFilters.forEach((filterId, index) => {
            const filter = document.getElementById(filterId);
            if (filter) {
                filter.addEventListener('change', () => {
                    const filterKeys = ['vegetarian', 'vegan', 'glutenFree'];
                    this.currentFilters[filterKeys[index]] = filter.checked;
                    this.currentPage = 1;
                    this.loadMenuItems();
                });
            }
        });

        // CSV file input
        const csvFileInput = document.getElementById('csvFileInput');
        if (csvFileInput) {
            csvFileInput.addEventListener('change', (e) => {
                const file = e.target.files[0];
                if (file) {
                    document.getElementById('selectedFileName').textContent = file.name;
                    document.getElementById('importBtn').disabled = false;
                } else {
                    document.getElementById('selectedFileName').textContent = '';
                    document.getElementById('importBtn').disabled = true;
                }
            });
        }
    }

    /**
     * Load menu items with current filters
     */
    static async loadMenuItems() {
        try {
            UI.showLoading(true);
            
            let result;
            
            // Use search API if there's a search term
            if (this.currentFilters.search) {
                const searchResults = await api.searchMenuItems(this.currentFilters.search);
                // Apply dietary filters to search results
                let filteredResults = searchResults;
                
                if (this.currentFilters.vegetarian || this.currentFilters.vegan || this.currentFilters.glutenFree) {
                    filteredResults = searchResults.filter(item => {
                        if (this.currentFilters.vegetarian && !item.is_vegetarian) return false;
                        if (this.currentFilters.vegan && !item.is_vegan) return false;
                        if (this.currentFilters.glutenFree && !item.is_gluten_free) return false;
                        return true;
                    });
                }
                
                // Manual pagination for search results
                const start = (this.currentPage - 1) * this.pageSize;
                const end = start + this.pageSize;
                const paginatedItems = filteredResults.slice(start, end);
                
                result = {
                    data: paginatedItems,
                    total: filteredResults.length,
                    page: this.currentPage,
                    page_size: this.pageSize
                };
            } else if (this.currentFilters.vegetarian || this.currentFilters.vegan || this.currentFilters.glutenFree) {
                // Use dietary restrictions API
                const dietaryItems = await api.getMenuItemsByDietary({
                    vegetarian: this.currentFilters.vegetarian,
                    vegan: this.currentFilters.vegan,
                    glutenFree: this.currentFilters.glutenFree
                });
                
                // Apply category filter if set
                let filteredItems = dietaryItems;
                if (this.currentFilters.categoryId) {
                    filteredItems = dietaryItems.filter(item => 
                        item.category_id == this.currentFilters.categoryId
                    );
                }
                
                // Manual pagination
                const start = (this.currentPage - 1) * this.pageSize;
                const end = start + this.pageSize;
                const paginatedItems = filteredItems.slice(start, end);
                
                result = {
                    data: paginatedItems,
                    total: filteredItems.length,
                    page: this.currentPage,
                    page_size: this.pageSize
                };
            } else {
                // Regular API call with filters
                result = await api.getMenuItems({
                    categoryId: this.currentFilters.categoryId || null,
                    page: this.currentPage,
                    pageSize: this.pageSize
                });
            }
            
            this.displayMenuItems(result.data);
            this.displayPagination(result);
            
        } catch (error) {
            APIUtils.handleError(error, 'Loading menu items');
            this.displayEmptyState('No menu items found');
        } finally {
            UI.showLoading(false);
        }
    }

    /**
     * Display menu items in grid
     */
    static displayMenuItems(items) {
        const container = document.getElementById('menuGrid');
        
        if (!items || items.length === 0) {
            this.displayEmptyState('No menu items found');
            return;
        }
        
        const html = items.map(item => UI.createMenuItemCard(item)).join('');
        container.innerHTML = html;
    }

    /**
     * Display empty state
     */
    static displayEmptyState(message = 'No menu items found') {
        const container = document.getElementById('menuGrid');
        container.innerHTML = UI.createEmptyState(
            'fas fa-utensils',
            'No Items Found',
            message
        );
    }

    /**
     * Display pagination controls
     */
    static displayPagination(result) {
        const container = document.getElementById('menuPagination');
        
        if (result.total <= this.pageSize) {
            container.innerHTML = '';
            return;
        }
        
        const html = UI.createPagination(
            result.page,
            result.total,
            result.page_size,
            'Menu.goToPage'
        );
        
        container.innerHTML = html;
    }

    /**
     * Go to specific page
     */
    static async goToPage(page) {
        this.currentPage = page;
        await this.loadMenuItems();
        UI.scrollToTop();
    }

    /**
     * Reset all filters
     */
    static resetFilters() {
        // Clear search input
        document.getElementById('menuSearch').value = '';
        
        // Reset category filter
        document.getElementById('categoryFilter').value = '';
        
        // Reset dietary filters
        document.getElementById('vegetarianFilter').checked = false;
        document.getElementById('veganFilter').checked = false;
        document.getElementById('glutenFreeFilter').checked = false;
        
        // Reset current filters object
        this.currentFilters = {
            search: '',
            categoryId: '',
            vegetarian: false,
            vegan: false,
            glutenFree: false
        };
        
        this.currentPage = 1;
        this.loadMenuItems();
    }

    /**
     * Get current active filters for display
     */
    static getActiveFiltersCount() {
        let count = 0;
        if (this.currentFilters.search) count++;
        if (this.currentFilters.categoryId) count++;
        if (this.currentFilters.vegetarian) count++;
        if (this.currentFilters.vegan) count++;
        if (this.currentFilters.glutenFree) count++;
        return count;
    }

    /**
     * Create and submit new menu item
     */
    static async createMenuItem(formData) {
        try {
            const itemData = {
                name: formData.itemName,
                description: formData.itemDescription || null,
                price: formData.itemPrice,
                category_id: parseInt(formData.itemCategory),
                is_available: formData.itemAvailable || false,
                is_vegetarian: formData.itemVegetarian || false,
                is_vegan: formData.itemVegan || false,
                is_gluten_free: formData.itemGlutenFree || false,
                calories: formData.itemCalories ? parseInt(formData.itemCalories) : null,
                prep_time_minutes: formData.itemPrepTime ? parseInt(formData.itemPrepTime) : null
            };

            // Validate data
            const errors = APIUtils.validateMenuItemForm(itemData);
            if (errors.length > 0) {
                UI.showNotification('Validation Error', errors.join(', '), 'error');
                return false;
            }

            const response = await api.createMenuItem(itemData);
            
            UI.showNotification('Success', `Menu item "${itemData.name}" created successfully!`, 'success');
            UI.closeModal('addMenuItemModal');
            
            // Reload menu items to show the new item
            await this.loadMenuItems();
            
            return true;
        } catch (error) {
            APIUtils.handleError(error, 'Creating menu item');
            return false;
        }
    }

    /**
     * Update existing menu item
     */
    static async updateMenuItem(itemId, formData) {
        try {
            const itemData = {
                name: formData.editItemName,
                description: formData.editItemDescription || null,
                price: formData.editItemPrice,
                category_id: parseInt(formData.editItemCategory),
                is_available: formData.editItemAvailable || false,
                is_vegetarian: formData.editItemVegetarian || false,
                is_vegan: formData.editItemVegan || false,
                is_gluten_free: formData.editItemGlutenFree || false,
                calories: formData.editItemCalories ? parseInt(formData.editItemCalories) : null,
                prep_time_minutes: formData.editItemPrepTime ? parseInt(formData.editItemPrepTime) : null
            };

            const response = await api.updateMenuItem(itemId, itemData);
            
            UI.showNotification('Success', `Menu item "${itemData.name}" updated successfully!`, 'success');
            UI.closeModal('editMenuItemModal');
            
            // Reload menu items to show the changes
            await this.loadMenuItems();
            
            return true;
        } catch (error) {
            APIUtils.handleError(error, 'Updating menu item');
            return false;
        }
    }

    /**
     * Delete menu item
     */
    static async deleteMenuItem(itemId) {
        try {
            const confirmed = await UI.confirmAction(
                'Delete Menu Item',
                'Are you sure you want to delete this menu item? This action cannot be undone.',
                'Delete',
                'Cancel'
            );
            
            if (!confirmed) return false;
            
            await api.deleteMenuItem(itemId, false); // Soft delete
            
            UI.showNotification('Success', 'Menu item deleted successfully!', 'success');
            UI.closeModal('editMenuItemModal');
            
            // Reload menu items
            await this.loadMenuItems();
            
            return true;
        } catch (error) {
            APIUtils.handleError(error, 'Deleting menu item');
            return false;
        }
    }

    /**
     * Load specific menu item for editing
     */
    static async loadMenuItemForEdit(itemId) {
        try {
            const item = await api.getMenuItemById(itemId);
            
            // Populate edit form
            UI.setFormData('editMenuItemForm', {
                editItemId: item.id,
                editItemName: item.name,
                editItemDescription: item.description,
                editItemPrice: item.price,
                editItemCategory: item.category_id,
                editItemAvailable: item.is_available,
                editItemVegetarian: item.is_vegetarian,
                editItemVegan: item.is_vegan,
                editItemGlutenFree: item.is_gluten_free,
                editItemCalories: item.calories,
                editItemPrepTime: item.prep_time_minutes
            });
            
            UI.showModal('editMenuItemModal');
            
        } catch (error) {
            APIUtils.handleError(error, 'Loading menu item');
        }
    }
}

// Categories Management
class Categories {
    static categories = [];

    /**
     * Load and display categories
     */
    static async loadCategories() {
        try {
            UI.showLoading(true);
            
            this.categories = await api.getCategories(false); // Include inactive categories
            
            // Get item counts for each category
            const categoriesWithCounts = await Promise.all(
                this.categories.map(async (category) => {
                    try {
                        const items = await api.getMenuItemsByCategory(category.id, false);
                        return { ...category, itemCount: items.length };
                    } catch (error) {
                        return { ...category, itemCount: 0 };
                    }
                })
            );
            
            this.displayCategories(categoriesWithCounts);
            
        } catch (error) {
            APIUtils.handleError(error, 'Loading categories');
            this.displayEmptyState();
        } finally {
            UI.showLoading(false);
        }
    }

    /**
     * Display categories in grid
     */
    static displayCategories(categories) {
        const container = document.getElementById('categoriesGrid');
        
        if (!categories || categories.length === 0) {
            this.displayEmptyState();
            return;
        }
        
        const html = categories.map(category => 
            UI.createCategoryCard(category, category.itemCount)
        ).join('');
        
        container.innerHTML = html;
    }

    /**
     * Display empty state for categories
     */
    static displayEmptyState() {
        const container = document.getElementById('categoriesGrid');
        container.innerHTML = UI.createEmptyState(
            'fas fa-tags',
            'No Categories Found',
            'Start by creating your first menu category'
        );
    }

    /**
     * Create new category
     */
    static async createCategory(formData) {
        try {
            const categoryData = {
                name: formData.categoryName,
                description: formData.categoryDescription || null,
                display_order: formData.categoryOrder || 0,
                is_active: formData.categoryActive || false
            };

            const response = await api.createCategory(categoryData);
            
            UI.showNotification('Success', `Category "${categoryData.name}" created successfully!`, 'success');
            UI.closeModal('addCategoryModal');
            
            // Reload categories and update filters
            await this.loadCategories();
            await Menu.loadCategories();
            
            return true;
        } catch (error) {
            APIUtils.handleError(error, 'Creating category');
            return false;
        }
    }
}

// Analytics Module
class Analytics {
    static stats = {};

    /**
     * Load analytics data
     */
    static async loadAnalytics() {
        try {
            UI.showLoading(true);
            
            const response = await api.getStats();
            this.stats = response.data;
            
            this.displayStats();
            await this.loadCategoryChart();
            await this.loadPriceChart();
            
        } catch (error) {
            APIUtils.handleError(error, 'Loading analytics');
        } finally {
            UI.showLoading(false);
        }
    }

    /**
     * Display statistics cards
     */
    static displayStats() {
        const container = document.getElementById('statsGrid');
        
        const statsCards = [
            UI.createStatCard('fas fa-tags', this.stats.active_categories, 'Active Categories', '#3498db'),
            UI.createStatCard('fas fa-utensils', this.stats.available_menu_items, 'Available Items', '#27ae60'),
            UI.createStatCard('fas fa-list', this.stats.total_menu_items, 'Total Items', '#9b59b6'),
            UI.createStatCard('fas fa-seedling', this.stats.total_ingredients, 'Ingredients', '#16a085')
        ];
        
        container.innerHTML = statsCards.join('');
    }

    /**
     * Load category distribution chart
     */
    static async loadCategoryChart() {
        try {
            const categories = await api.getCategories();
            const chartContainer = document.getElementById('categoryChart');
            
            // Get item counts for each category
            const categoryData = await Promise.all(
                categories.map(async (category) => {
                    const items = await api.getMenuItemsByCategory(category.id);
                    return {
                        name: category.name,
                        count: items.length,
                        color: APIUtils.getCategoryColor(category.name)
                    };
                })
            );
            
            // Filter out empty categories
            const nonEmptyCategories = categoryData.filter(cat => cat.count > 0);
            
            if (nonEmptyCategories.length === 0) {
                chartContainer.innerHTML = '<p class="text-center">No data available</p>';
                return;
            }
            
            // Create simple bar chart
            const maxCount = Math.max(...nonEmptyCategories.map(cat => cat.count));
            
            const chartHTML = nonEmptyCategories.map(category => {
                const percentage = (category.count / maxCount) * 100;
                return `
                    <div class="chart-bar" style="margin-bottom: 10px;">
                        <div style="display: flex; justify-content: space-between; margin-bottom: 5px; font-size: 0.9rem;">
                            <span>${category.name}</span>
                            <span>${category.count} items</span>
                        </div>
                        <div style="background-color: #f0f0f0; border-radius: 4px; height: 20px;">
                            <div style="background-color: ${category.color}; height: 100%; width: ${percentage}%; border-radius: 4px; transition: width 0.3s ease;"></div>
                        </div>
                    </div>
                `;
            }).join('');
            
            chartContainer.innerHTML = chartHTML;
            
        } catch (error) {
            console.error('Error loading category chart:', error);
            document.getElementById('categoryChart').innerHTML = '<p class="text-center">Error loading chart</p>';
        }
    }

    /**
     * Load price distribution chart
     */
    static async loadPriceChart() {
        try {
            const result = await api.getMenuItems({ page: 1, pageSize: 1000 });
            const items = result.data;
            const chartContainer = document.getElementById('priceChart');
            
            if (!items || items.length === 0) {
                chartContainer.innerHTML = '<p class="text-center">No data available</p>';
                return;
            }
            
            // Create price ranges
            const priceRanges = [
                { min: 0, max: 10, label: '$0-10', count: 0 },
                { min: 10, max: 20, label: '$10-20', count: 0 },
                { min: 20, max: 30, label: '$20-30', count: 0 },
                { min: 30, max: Infinity, label: '$30+', count: 0 }
            ];
            
            // Count items in each range
            items.forEach(item => {
                const price = parseFloat(item.price);
                for (const range of priceRanges) {
                    if (price >= range.min && price < range.max) {
                        range.count++;
                        break;
                    }
                }
            });
            
            const maxCount = Math.max(...priceRanges.map(range => range.count));
            const colors = ['#3498db', '#27ae60', '#f39c12', '#e74c3c'];
            
            const chartHTML = priceRanges.map((range, index) => {
                const percentage = maxCount > 0 ? (range.count / maxCount) * 100 : 0;
                return `
                    <div class="chart-bar" style="margin-bottom: 10px;">
                        <div style="display: flex; justify-content: space-between; margin-bottom: 5px; font-size: 0.9rem;">
                            <span>${range.label}</span>
                            <span>${range.count} items</span>
                        </div>
                        <div style="background-color: #f0f0f0; border-radius: 4px; height: 20px;">
                            <div style="background-color: ${colors[index]}; height: 100%; width: ${percentage}%; border-radius: 4px; transition: width 0.3s ease;"></div>
                        </div>
                    </div>
                `;
            }).join('');
            
            chartContainer.innerHTML = chartHTML;
            
        } catch (error) {
            console.error('Error loading price chart:', error);
            document.getElementById('priceChart').innerHTML = '<p class="text-center">Error loading chart</p>';
        }
    }
}

// Global functions for menu operations
window.editMenuItem = (itemId) => Menu.loadMenuItemForEdit(itemId);
window.viewCategoryItems = (categoryId) => {
    // Switch to menu tab and filter by category
    document.getElementById('categoryFilter').value = categoryId;
    Menu.currentFilters.categoryId = categoryId;
    Menu.currentPage = 1;
    UI.switchTab('menu');
};

// Export for use in other modules
window.Menu = Menu;
window.Categories = Categories;
window.Analytics = Analytics;
