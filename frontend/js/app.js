/**
 * Main Application Controller
 * Initializes the restaurant management system frontend
 */

class App {
    static currentTab = 'menu';
    static isInitialized = false;

    /**
     * Initialize the application
     */
    static async init() {
        if (this.isInitialized) return;
        
        try {
            console.log('Initializing Restaurant Management System...');
            
            // Show loading while initializing
            UI.showLoading(true);
            
            // Check API connectivity
            await this.checkAPIConnection();
            
            // Initialize modules
            await this.initializeModules();
            
            // Setup global event listeners
            this.setupGlobalEventListeners();
            
            // Load initial data
            await this.loadInitialData();
            
            this.isInitialized = true;
            
            UI.showNotification(
                'System Ready', 
                'Restaurant Management System loaded successfully!', 
                'success', 
                3000
            );
            
            console.log('Restaurant Management System initialized successfully');
            
        } catch (error) {
            console.error('Failed to initialize application:', error);
            this.showConnectionError();
        } finally {
            UI.showLoading(false);
        }
    }

    /**
     * Check API connection
     */
    static async checkAPIConnection() {
        try {
            const response = await api.healthCheck();
            console.log('API Health Check:', response.message);
        } catch (error) {
            throw new Error(`Cannot connect to API server. Please ensure the server is running at ${api.baseUrl}`);
        }
    }

    /**
     * Initialize all modules
     */
    static async initializeModules() {
        // Initialize menu module (default tab)
        await Menu.init();
        
        // Initialize admin module
        await Admin.init();
        
        console.log('All modules initialized');
    }

    /**
     * Setup global event listeners
     */
    static setupGlobalEventListeners() {
        // Tab navigation
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const tabName = btn.dataset.tab;
                this.switchTab(tabName);
            });
        });

        // Global keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            // Escape key closes modals
            if (e.key === 'Escape') {
                this.closeAllModals();
            }
            
            // Ctrl/Cmd + K for search
            if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                e.preventDefault();
                const searchInput = document.getElementById('menuSearch');
                if (searchInput && !document.querySelector('.modal.active')) {
                    searchInput.focus();
                }
            }
            
            // Alt + N for new menu item
            if (e.altKey && e.key === 'n') {
                e.preventDefault();
                if (this.currentTab === 'menu' || this.currentTab === 'admin') {
                    Admin.showAddMenuItemModal();
                }
            }
        });

        // Click outside modal to close
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('modal')) {
                this.closeAllModals();
            }
        });

        // Handle browser back/forward
        window.addEventListener('popstate', () => {
            // Handle browser navigation if needed
        });

        // Auto-refresh data periodically (optional)
        if (this.shouldAutoRefresh()) {
            setInterval(async () => {
                if (document.visibilityState === 'visible') {
                    await this.refreshCurrentTabData();
                }
            }, 30000); // Refresh every 30 seconds when tab is visible
        }

        console.log('Global event listeners setup complete');
    }

    /**
     * Load initial data for the application
     */
    static async loadInitialData() {
        // The Menu.init() already loads the initial menu data
        // This method can be used to preload other critical data
        
        // Preload categories for better UX
        try {
            const categories = await api.getCategories();
            console.log(`Loaded ${categories.length} categories`);
        } catch (error) {
            console.warn('Could not preload categories:', error);
        }
    }

    /**
     * Switch between application tabs
     */
    static async switchTab(tabName) {
        if (this.currentTab === tabName) return;
        
        this.currentTab = tabName;
        UI.updatePageTitle(this.getTabTitle(tabName));
        UI.switchTab(tabName);
        
        // Track tab usage for analytics (optional)
        console.log(`Switched to ${tabName} tab`);
    }

    /**
     * Get tab title for page title
     */
    static getTabTitle(tabName) {
        const titles = {
            menu: 'Menu',
            categories: 'Categories',
            admin: 'Administration',
            analytics: 'Analytics'
        };
        return titles[tabName] || 'Dashboard';
    }

    /**
     * Close all open modals
     */
    static closeAllModals() {
        document.querySelectorAll('.modal.active').forEach(modal => {
            modal.classList.remove('active');
        });
    }

    /**
     * Show connection error
     */
    static showConnectionError() {
        const errorMessage = `
            <div style="text-align: center; padding: 2rem; color: var(--danger-color);">
                <i class="fas fa-exclamation-triangle" style="font-size: 3rem; margin-bottom: 1rem;"></i>
                <h2>Connection Error</h2>
                <p>Cannot connect to the Restaurant Management API.</p>
                <p>Please ensure the API server is running:</p>
                <code style="background: #f8f9fa; padding: 10px; border-radius: 4px; display: inline-block; margin: 1rem 0;">
                    python api/main.py
                </code>
                <br>
                <button class="btn btn-primary" onclick="location.reload()">
                    <i class="fas fa-sync-alt"></i> Retry Connection
                </button>
            </div>
        `;
        
        document.querySelector('.main').innerHTML = errorMessage;
    }

    /**
     * Check if auto-refresh should be enabled
     */
    static shouldAutoRefresh() {
        // Enable auto-refresh in development, disable in production
        return window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
    }

    /**
     * Refresh current tab data
     */
    static async refreshCurrentTabData() {
        try {
            switch (this.currentTab) {
                case 'menu':
                    await Menu.loadMenuItems();
                    break;
                case 'categories':
                    await Categories.loadCategories();
                    break;
                case 'admin':
                    await Admin.loadAdminData();
                    break;
                case 'analytics':
                    await Analytics.loadAnalytics();
                    break;
            }
        } catch (error) {
            // Silent refresh errors to avoid annoying users
            console.warn('Auto-refresh failed:', error);
        }
    }

    /**
     * Handle application errors globally
     */
    static handleGlobalError(error) {
        console.error('Global application error:', error);
        
        UI.showNotification(
            'Application Error',
            'An unexpected error occurred. Please refresh the page if the problem persists.',
            'error',
            0 // Don't auto-hide
        );
    }

    /**
     * Get application info
     */
    static getAppInfo() {
        return {
            version: '1.0.0',
            name: 'Restaurant Management System',
            author: 'RestaurantOS Team',
            apiUrl: api.baseUrl,
            features: [
                'Menu Management',
                'Category Organization', 
                'CSV Import/Export',
                'Search & Filtering',
                'Analytics Dashboard',
                'Responsive Design'
            ]
        };
    }

    /**
     * Show application info
     */
    static showAppInfo() {
        const info = this.getAppInfo();
        
        const infoMessage = `
            <strong>${info.name}</strong><br>
            Version: ${info.version}<br>
            API: ${info.apiUrl}<br><br>
            <strong>Features:</strong><br>
            ${info.features.map(f => `• ${f}`).join('<br>')}
        `;
        
        UI.showNotification('Application Info', infoMessage, 'info', 10000);
    }
}

// Global error handling
window.addEventListener('error', (e) => {
    App.handleGlobalError(e.error);
});

window.addEventListener('unhandledrejection', (e) => {
    App.handleGlobalError(e.reason);
});

// Initialize application when DOM is loaded
document.addEventListener('DOMContentLoaded', async () => {
    console.log('DOM loaded, initializing Restaurant Management System...');
    await App.init();
});

// Global utility functions
window.App = App;

// Keyboard shortcuts help
window.showKeyboardShortcuts = () => {
    const shortcuts = `
        <strong>Keyboard Shortcuts:</strong><br><br>
        <kbd>Escape</kbd> - Close modals<br>
        <kbd>Ctrl+K</kbd> - Focus search<br>
        <kbd>Alt+N</kbd> - New menu item<br>
        <kbd>F5</kbd> - Refresh page
    `;
    
    UI.showNotification('Keyboard Shortcuts', shortcuts, 'info', 8000);
};

// Add keyboard shortcut info to help menu
console.log('🍽️ Restaurant Management System');
console.log('Keyboard shortcuts available:');
console.log('- Escape: Close modals');
console.log('- Ctrl+K: Focus search');
console.log('- Alt+N: New menu item');
console.log('- Type showKeyboardShortcuts() for help');
console.log('- Type App.showAppInfo() for app information');
