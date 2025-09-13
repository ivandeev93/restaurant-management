/**
 * API Client for Restaurant Management System
 * Handles all communication with the FastAPI backend
 */

class RestaurantAPI {
    constructor(baseUrl = 'http://localhost:8000') {
        this.baseUrl = baseUrl;
    }

    /**
     * Generic API request method
     */
    async request(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };

        try {
            const response = await fetch(url, config);
            
            // Handle non-JSON responses (like CSV downloads)
            if (response.headers.get('content-type')?.includes('text/csv')) {
                return response;
            }
            
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.detail || data.message || `HTTP ${response.status}`);
            }
            
            return data;
        } catch (error) {
            console.error(`API Error (${endpoint}):`, error);
            throw error;
        }
    }

    // Health check
    async healthCheck() {
        return this.request('/');
    }

    // Categories API
    async getCategories(activeOnly = true) {
        const params = new URLSearchParams({ active_only: activeOnly });
        return this.request(`/categories?${params}`);
    }

    async getCategoryById(id) {
        return this.request(`/categories/${id}`);
    }

    async createCategory(categoryData) {
        return this.request('/categories', {
            method: 'POST',
            body: JSON.stringify(categoryData)
        });
    }

    async updateCategory(id, categoryData) {
        return this.request(`/categories/${id}`, {
            method: 'PUT',
            body: JSON.stringify(categoryData)
        });
    }

    async deleteCategory(id) {
        return this.request(`/categories/${id}`, {
            method: 'DELETE'
        });
    }

    // Menu Items API
    async getMenuItems(params = {}) {
        const queryParams = new URLSearchParams();
        
        if (params.categoryId) queryParams.append('category_id', params.categoryId);
        if (params.availableOnly !== undefined) queryParams.append('available_only', params.availableOnly);
        if (params.page) queryParams.append('page', params.page);
        if (params.pageSize) queryParams.append('page_size', params.pageSize);
        if (params.search) queryParams.append('search', params.search);
        
        return this.request(`/menu-items?${queryParams}`);
    }

    async getMenuItemById(id) {
        return this.request(`/menu-items/${id}`);
    }

    async createMenuItem(itemData) {
        return this.request('/menu-items', {
            method: 'POST',
            body: JSON.stringify(itemData)
        });
    }

    async updateMenuItem(id, itemData) {
        return this.request(`/menu-items/${id}`, {
            method: 'PUT',
            body: JSON.stringify(itemData)
        });
    }

    async deleteMenuItem(id, hardDelete = false) {
        const params = new URLSearchParams({ hard_delete: hardDelete });
        return this.request(`/menu-items/${id}?${params}`, {
            method: 'DELETE'
        });
    }

    async getMenuItemsByCategory(categoryId, availableOnly = true) {
        const params = new URLSearchParams({ available_only: availableOnly });
        return this.request(`/menu-items/by-category/${categoryId}?${params}`);
    }

    async getMenuItemsByDietary(dietary = {}) {
        const params = new URLSearchParams();
        
        if (dietary.vegetarian) params.append('vegetarian', true);
        if (dietary.vegan) params.append('vegan', true);
        if (dietary.glutenFree) params.append('gluten_free', true);
        
        return this.request(`/menu-items/dietary?${params}`);
    }

    // Search API
    async searchMenuItems(searchTerm, minLength = 2) {
        if (searchTerm.length < minLength) {
            throw new Error(`Search term must be at least ${minLength} characters long`);
        }
        
        const params = new URLSearchParams({ 
            q: searchTerm, 
            min_length: minLength 
        });
        return this.request(`/search?${params}`);
    }

    // Statistics API
    async getStats() {
        return this.request('/stats');
    }

    // CSV Import/Export API
    async importMenuFromCSV(file, updateExisting = false) {
        const formData = new FormData();
        formData.append('file', file);
        
        const params = new URLSearchParams({ update_existing: updateExisting });
        
        return this.request(`/menu-items/import-csv?${params}`, {
            method: 'POST',
            headers: {}, // Remove Content-Type to let browser set boundary for FormData
            body: formData
        });
    }

    async exportMenuToCSV(categoryId = null, availableOnly = true) {
        const params = new URLSearchParams({ available_only: availableOnly });
        if (categoryId) params.append('category_id', categoryId);
        
        const response = await this.request(`/menu-items/export-csv?${params}`, {
            method: 'GET'
        });
        
        return response; // This will be the raw response for file download
    }

    // Ingredients API
    async getIngredients() {
        return this.request('/ingredients');
    }

    async getIngredientById(id) {
        return this.request(`/ingredients/${id}`);
    }

    async createIngredient(ingredientData) {
        return this.request('/ingredients', {
            method: 'POST',
            body: JSON.stringify(ingredientData)
        });
    }
}

// Global API instance
const api = new RestaurantAPI();

// Utility functions for common operations
const APIUtils = {
    /**
     * Handle API errors and show user-friendly messages
     */
    handleError(error, context = 'Operation') {
        console.error(`${context} failed:`, error);
        
        let message = 'An unexpected error occurred';
        if (error.message.includes('fetch')) {
            message = 'Could not connect to server. Please make sure the API is running.';
        } else if (error.message) {
            message = error.message;
        }
        
        UI.showNotification(`${context} Failed`, message, 'error');
        return false;
    },

    /**
     * Format price for display
     */
    formatPrice(price) {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD'
        }).format(price);
    },

    /**
     * Format date for display
     */
    formatDate(dateString) {
        return new Intl.DateTimeFormat('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        }).format(new Date(dateString));
    },

    /**
     * Debounce function for search input
     */
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    /**
     * Download file from blob
     */
    downloadFile(blob, filename) {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
    },

    /**
     * Validate form data
     */
    validateMenuItemForm(data) {
        const errors = [];
        
        if (!data.name || data.name.trim().length === 0) {
            errors.push('Name is required');
        }
        
        if (!data.price || data.price <= 0) {
            errors.push('Price must be greater than 0');
        }
        
        if (!data.category_id) {
            errors.push('Category is required');
        }
        
        if (data.calories && data.calories < 0) {
            errors.push('Calories cannot be negative');
        }
        
        if (data.prep_time_minutes && data.prep_time_minutes < 0) {
            errors.push('Prep time cannot be negative');
        }
        
        return errors;
    },

    /**
     * Get dietary badges for a menu item
     */
    getDietaryBadges(item) {
        const badges = [];
        
        if (item.is_vegetarian) {
            badges.push({ text: '🌱 Vegetarian', class: 'vegetarian' });
        }
        if (item.is_vegan) {
            badges.push({ text: '🌿 Vegan', class: 'vegan' });
        }
        if (item.is_gluten_free) {
            badges.push({ text: '🌾 Gluten-Free', class: 'gluten-free' });
        }
        
        return badges;
    },

    /**
     * Get category color based on name
     */
    getCategoryColor(categoryName) {
        const colors = {
            'Appetizers': '#e74c3c',
            'Soups & Salads': '#27ae60',
            'Main Courses': '#3498db',
            'Pasta & Pizza': '#e67e22',
            'Seafood': '#16a085',
            'Meat & Poultry': '#8e44ad',
            'Vegetarian': '#2ecc71',
            'Desserts': '#f39c12',
            'Beverages': '#9b59b6'
        };
        
        return colors[categoryName] || '#95a5a6';
    }
}

// Export for use in other modules
window.RestaurantAPI = RestaurantAPI;
window.api = api;
window.APIUtils = APIUtils;
