/**
 * Admin Module
 * Handles administrative functions like CSV import/export and form management
 */

class Admin {
    /**
     * Initialize admin functionality
     */
    static async init() {
        await this.loadAdminData();
        this.setupEventListeners();
    }

    /**
     * Load data needed for admin interface
     */
    static async loadAdminData() {
        try {
            // Load categories for export filter
            const categories = await api.getCategories();
            UI.populateSelect('exportCategoryFilter', categories, 'id', 'name', 'All Categories');
            
            // Load statistics for admin dashboard
            const statsResponse = await api.getStats();
            this.displayAdminStats(statsResponse.data);
            
        } catch (error) {
            APIUtils.handleError(error, 'Loading admin data');
        }
    }

    /**
     * Setup admin event listeners
     */
    static setupEventListeners() {
        // Add menu item form
        const addMenuItemForm = document.getElementById('addMenuItemForm');
        if (addMenuItemForm) {
            addMenuItemForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const formData = UI.getFormData('addMenuItemForm');
                await Menu.createMenuItem(formData);
            });
        }

        // Edit menu item form
        const editMenuItemForm = document.getElementById('editMenuItemForm');
        if (editMenuItemForm) {
            editMenuItemForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const formData = UI.getFormData('editMenuItemForm');
                const itemId = parseInt(formData.editItemId);
                await Menu.updateMenuItem(itemId, formData);
            });
        }

        // Add category form
        const addCategoryForm = document.getElementById('addCategoryForm');
        if (addCategoryForm) {
            addCategoryForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const formData = UI.getFormData('addCategoryForm');
                await Categories.createCategory(formData);
            });
        }
    }

    /**
     * Display admin statistics
     */
    static displayAdminStats(stats) {
        // This could be used to show quick stats in admin panel
        console.log('Admin stats loaded:', stats);
    }

    /**
     * Import CSV file
     */
    static async importCSV() {
        const fileInput = document.getElementById('csvFileInput');
        const file = fileInput.files[0];
        
        if (!file) {
            UI.showNotification('Error', 'Please select a CSV file first', 'error');
            return;
        }

        if (!file.name.toLowerCase().endsWith('.csv')) {
            UI.showNotification('Error', 'Please select a valid CSV file', 'error');
            return;
        }

        try {
            UI.showLoading(true);
            
            const updateExisting = await UI.confirmAction(
                'Import Options',
                'Do you want to update existing menu items if they have the same name?',
                'Update Existing',
                'Skip Existing'
            );

            const response = await api.importMenuFromCSV(file, updateExisting);
            
            if (response.success) {
                const data = response.data;
                let message = `Import completed successfully!\n`;
                message += `• ${data.successful_imports} items created\n`;
                message += `• ${data.updated_items} items updated\n`;
                message += `• ${data.skipped_items} items skipped`;
                
                if (data.errors && data.errors.length > 0) {
                    message += `\n• ${data.errors.length} errors occurred`;
                }
                
                UI.showNotification('Import Successful', message, 'success', 8000);
                
                // Clear file input
                fileInput.value = '';
                document.getElementById('selectedFileName').textContent = '';
                document.getElementById('importBtn').disabled = true;
                
                // Reload menu items to show imported data
                await Menu.loadMenuItems();
                
            } else {
                UI.showNotification('Import Failed', response.message, 'error');
            }
            
        } catch (error) {
            APIUtils.handleError(error, 'Importing CSV');
        } finally {
            UI.showLoading(false);
        }
    }

    /**
     * Export menu to CSV
     */
    static async exportCSV() {
        try {
            UI.showLoading(true);
            
            const categoryFilter = document.getElementById('exportCategoryFilter');
            const availableOnlyFilter = document.getElementById('exportAvailableOnly');
            
            const categoryId = categoryFilter.value || null;
            const availableOnly = availableOnlyFilter.checked;
            
            const response = await api.exportMenuToCSV(categoryId, availableOnly);
            
            // Create blob and download
            const blob = await response.blob();
            const timestamp = new Date().toISOString().slice(0, 19).replace(/:/g, '-');
            const categoryName = categoryId ? 
                categoryFilter.options[categoryFilter.selectedIndex].text.replace(/\s+/g, '_') : 
                'all';
            const filename = `menu_export_${categoryName}_${timestamp}.csv`;
            
            APIUtils.downloadFile(blob, filename);
            
            UI.showNotification('Export Successful', `Menu exported as ${filename}`, 'success');
            
        } catch (error) {
            APIUtils.handleError(error, 'Exporting menu');
        } finally {
            UI.showLoading(false);
        }
    }

    /**
     * Show add menu item modal with prepared form
     */
    static showAddMenuItemModal() {
        // Reset form
        document.getElementById('addMenuItemForm').reset();
        
        // Set default values
        document.getElementById('itemAvailable').checked = true;
        
        UI.showModal('addMenuItemModal');
    }

    /**
     * Show add category modal with prepared form
     */
    static showAddCategoryModal() {
        // Reset form
        document.getElementById('addCategoryForm').reset();
        
        // Set default values
        document.getElementById('categoryActive').checked = true;
        document.getElementById('categoryOrder').value = 0;
        
        UI.showModal('addCategoryModal');
    }

    /**
     * Delete menu item (called from edit modal)
     */
    static async deleteMenuItem() {
        const itemId = parseInt(document.getElementById('editItemId').value);
        if (itemId) {
            await Menu.deleteMenuItem(itemId);
        }
    }

    /**
     * Bulk operations
     */
    static async bulkUpdateAvailability(categoryId, available) {
        try {
            UI.showLoading(true);
            
            const items = await api.getMenuItemsByCategory(categoryId, false);
            
            const updatePromises = items.map(item => 
                api.updateMenuItem(item.id, { is_available: available })
            );
            
            await Promise.all(updatePromises);
            
            const action = available ? 'enabled' : 'disabled';
            UI.showNotification(
                'Bulk Update Successful', 
                `${items.length} items ${action} successfully`, 
                'success'
            );
            
            // Reload menu
            await Menu.loadMenuItems();
            
        } catch (error) {
            APIUtils.handleError(error, 'Bulk updating items');
        } finally {
            UI.showLoading(false);
        }
    }

    /**
     * Create sample menu data
     */
    static async createSampleData() {
        try {
            const confirmed = await UI.confirmAction(
                'Create Sample Data',
                'This will create sample menu items for demonstration. Continue?',
                'Create Sample Data',
                'Cancel'
            );
            
            if (!confirmed) return;
            
            UI.showLoading(true);
            
            const sampleItems = [
                {
                    name: 'Demo Appetizer Platter',
                    description: 'A selection of our finest appetizers',
                    price: 16.99,
                    category_id: 1, // Appetizers
                    is_vegetarian: true,
                    calories: 320
                },
                {
                    name: 'Demo Chef Special',
                    description: 'Today\'s special creation by our chef',
                    price: 28.99,
                    category_id: 3, // Main Courses
                    is_gluten_free: true,
                    prep_time_minutes: 35,
                    calories: 580
                }
            ];
            
            const createPromises = sampleItems.map(item => api.createMenuItem(item));
            await Promise.all(createPromises);
            
            UI.showNotification(
                'Sample Data Created',
                `${sampleItems.length} sample items added to your menu`,
                'success'
            );
            
            // Reload menu
            await Menu.loadMenuItems();
            
        } catch (error) {
            APIUtils.handleError(error, 'Creating sample data');
        } finally {
            UI.showLoading(false);
        }
    }

    /**
     * Backup/restore functionality
     */
    static async backupMenu() {
        try {
            UI.showLoading(true);
            
            // Export all menu data
            const response = await api.exportMenuToCSV(null, false); // All categories, including unavailable
            
            const blob = await response.blob();
            const timestamp = new Date().toISOString().slice(0, 10);
            const filename = `menu_backup_${timestamp}.csv`;
            
            APIUtils.downloadFile(blob, filename);
            
            UI.showNotification(
                'Backup Created',
                `Complete menu backup saved as ${filename}`,
                'success'
            );
            
        } catch (error) {
            APIUtils.handleError(error, 'Creating backup');
        } finally {
            UI.showLoading(false);
        }
    }
}

// Global functions for admin operations
window.showAddMenuItemModal = () => Admin.showAddMenuItemModal();
window.showAddCategoryModal = () => Admin.showAddCategoryModal();
window.deleteMenuItem = () => Admin.deleteMenuItem();
window.importCSV = () => Admin.importCSV();
window.exportCSV = () => Admin.exportCSV();

// Export for use in other modules
window.Admin = Admin;
