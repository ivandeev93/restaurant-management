/**
 * UI Utilities for Restaurant Management System
 * Handles DOM manipulation, notifications, and user interface interactions
 */

class UI {
    /**
     * Show/hide loading overlay
     */
    static showLoading(show = true) {
        const overlay = document.getElementById('loadingOverlay');
        if (show) {
            overlay.classList.add('active');
        } else {
            overlay.classList.remove('active');
        }
    }

    /**
     * Show notification to user
     */
    static showNotification(title, message, type = 'info', duration = 5000) {
        const container = document.getElementById('notificationContainer');
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        
        const notificationId = 'notif-' + Date.now();
        notification.id = notificationId;
        
        notification.innerHTML = `
            <div class="notification-header">
                <div class="notification-title">${title}</div>
                <button class="notification-close" onclick="UI.closeNotification('${notificationId}')">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="notification-message">${message}</div>
        `;
        
        container.appendChild(notification);
        
        // Auto-remove notification
        if (duration > 0) {
            setTimeout(() => {
                UI.closeNotification(notificationId);
            }, duration);
        }
        
        return notificationId;
    }

    /**
     * Close notification
     */
    static closeNotification(notificationId) {
        const notification = document.getElementById(notificationId);
        if (notification) {
            notification.style.animation = 'notificationSlideOut 0.3s ease';
            setTimeout(() => {
                notification.remove();
            }, 300);
        }
    }

    /**
     * Switch between tabs
     */
    static switchTab(tabName) {
        // Hide all tab contents
        document.querySelectorAll('.tab-content').forEach(tab => {
            tab.classList.remove('active');
        });
        
        // Remove active class from all nav buttons
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        
        // Show selected tab
        const targetTab = document.getElementById(`${tabName}-tab`);
        const targetBtn = document.querySelector(`[data-tab="${tabName}"]`);
        
        if (targetTab) {
            targetTab.classList.add('active');
        }
        if (targetBtn) {
            targetBtn.classList.add('active');
        }
        
        // Load tab-specific content
        this.loadTabContent(tabName);
    }

    /**
     * Load content for specific tab
     */
    static async loadTabContent(tabName) {
        this.showLoading(true);
        
        try {
            switch (tabName) {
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
            APIUtils.handleError(error, 'Loading tab content');
        } finally {
            this.showLoading(false);
        }
    }

    /**
     * Show modal
     */
    static showModal(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.add('active');
            
            // Focus first input
            const firstInput = modal.querySelector('input, textarea, select');
            if (firstInput) {
                setTimeout(() => firstInput.focus(), 100);
            }
        }
    }

    /**
     * Close modal
     */
    static closeModal(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.remove('active');
            
            // Reset form if it exists
            const form = modal.querySelector('form');
            if (form) {
                form.reset();
            }
        }
    }

    /**
     * Populate select dropdown with options
     */
    static populateSelect(selectId, options, valueField = 'id', textField = 'name', defaultOption = null) {
        const select = document.getElementById(selectId);
        if (!select) return;
        
        select.innerHTML = '';
        
        if (defaultOption) {
            const option = document.createElement('option');
            option.value = '';
            option.textContent = defaultOption;
            select.appendChild(option);
        }
        
        options.forEach(item => {
            const option = document.createElement('option');
            option.value = item[valueField];
            option.textContent = item[textField];
            select.appendChild(option);
        });
    }

    /**
     * Create empty state message
     */
    static createEmptyState(iconClass, title, message) {
        return `
            <div class="empty-state">
                <i class="${iconClass}"></i>
                <h3>${title}</h3>
                <p>${message}</p>
            </div>
        `;
    }

    /**
     * Create pagination controls
     */
    static createPagination(current, total, pageSize, onPageChange) {
        const totalPages = Math.ceil(total / pageSize);
        
        if (totalPages <= 1) {
            return '';
        }
        
        let html = '<div class="pagination">';
        
        // Previous button
        const prevDisabled = current <= 1 ? 'disabled' : '';
        html += `
            <button ${prevDisabled} onclick="${onPageChange}(${current - 1})">
                <i class="fas fa-chevron-left"></i> Previous
            </button>
        `;
        
        // Page numbers (show first, last, current and nearby pages)
        const pages = [];
        
        // Always show first page
        if (current > 3) {
            pages.push(1);
            if (current > 4) pages.push('...');
        }
        
        // Show current page and neighbors
        for (let i = Math.max(1, current - 2); i <= Math.min(totalPages, current + 2); i++) {
            pages.push(i);
        }
        
        // Always show last page
        if (current < totalPages - 2) {
            if (current < totalPages - 3) pages.push('...');
            pages.push(totalPages);
        }
        
        pages.forEach(page => {
            if (page === '...') {
                html += '<span class="pagination-ellipsis">...</span>';
            } else {
                const activeClass = page === current ? 'active' : '';
                html += `
                    <button class="${activeClass}" onclick="${onPageChange}(${page})">
                        ${page}
                    </button>
                `;
            }
        });
        
        // Next button
        const nextDisabled = current >= totalPages ? 'disabled' : '';
        html += `
            <button ${nextDisabled} onclick="${onPageChange}(${current + 1})">
                Next <i class="fas fa-chevron-right"></i>
            </button>
        `;
        
        // Page info
        const startItem = (current - 1) * pageSize + 1;
        const endItem = Math.min(current * pageSize, total);
        html += `
            <div class="pagination-info">
                Showing ${startItem}-${endItem} of ${total} items
            </div>
        `;
        
        html += '</div>';
        return html;
    }

    /**
     * Format menu item card HTML
     */
    static createMenuItemCard(item) {
        const dietaryBadges = APIUtils.getDietaryBadges(item);
        const badgesHtml = dietaryBadges.map(badge => 
            `<span class="dietary-badge ${badge.class}">${badge.text}</span>`
        ).join('');
        
        const availableClass = item.is_available ? '' : 'unavailable';
        const availableStatus = item.is_available ? 
            '<i class="fas fa-check-circle" style="color: var(--success-color);"></i> Available' :
            '<i class="fas fa-times-circle" style="color: var(--danger-color);"></i> Unavailable';
        
        return `
            <div class="menu-item ${availableClass}" onclick="editMenuItem(${item.id})">
                <div class="menu-item-header">
                    <h3 class="menu-item-title">${item.name}</h3>
                    <div class="menu-item-price">${APIUtils.formatPrice(item.price)}</div>
                </div>
                
                <div class="menu-item-category" style="background-color: ${APIUtils.getCategoryColor(item.category_name)}">
                    ${item.category_name}
                </div>
                
                ${item.description ? `<p class="menu-item-description">${item.description}</p>` : ''}
                
                <div class="menu-item-details">
                    ${item.calories ? `<div class="detail-item"><i class="fas fa-fire"></i> ${item.calories} cal</div>` : ''}
                    ${item.prep_time_minutes ? `<div class="detail-item"><i class="fas fa-clock"></i> ${item.prep_time_minutes} min</div>` : ''}
                    <div class="detail-item">${availableStatus}</div>
                </div>
                
                ${badgesHtml ? `<div class="dietary-badges">${badgesHtml}</div>` : ''}
            </div>
        `;
    }

    /**
     * Format category card HTML
     */
    static createCategoryCard(category, itemCount = 0) {
        const statusClass = category.is_active ? 'status-active' : 'status-inactive';
        const statusText = category.is_active ? 'Active' : 'Inactive';
        const statusIcon = category.is_active ? 'fas fa-check-circle' : 'fas fa-times-circle';
        
        return `
            <div class="category-card" onclick="viewCategoryItems(${category.id})">
                <div class="category-header">
                    <h3 class="category-name">${category.name}</h3>
                    <div class="category-count">${itemCount} items</div>
                </div>
                
                ${category.description ? `<p class="category-description">${category.description}</p>` : ''}
                
                <div class="category-status ${statusClass}">
                    <i class="${statusIcon}"></i>
                    <span>${statusText}</span>
                </div>
            </div>
        `;
    }

    /**
     * Format admin card HTML
     */
    static createAdminCard(title, description, iconClass, buttonText, buttonAction) {
        return `
            <div class="admin-card">
                <h3><i class="${iconClass}"></i> ${title}</h3>
                <p>${description}</p>
                <button class="btn btn-primary" onclick="${buttonAction}">
                    <i class="${iconClass}"></i> ${buttonText}
                </button>
            </div>
        `;
    }

    /**
     * Format stat card HTML
     */
    static createStatCard(iconClass, number, label, color = 'var(--primary-color)') {
        return `
            <div class="stat-card">
                <div class="stat-icon" style="color: ${color}">
                    <i class="${iconClass}"></i>
                </div>
                <div class="stat-number">${number}</div>
                <div class="stat-label">${label}</div>
            </div>
        `;
    }

    /**
     * Clear container content
     */
    static clearContainer(containerId) {
        const container = document.getElementById(containerId);
        if (container) {
            container.innerHTML = '';
        }
    }

    /**
     * Set container content
     */
    static setContainerContent(containerId, content) {
        const container = document.getElementById(containerId);
        if (container) {
            container.innerHTML = content;
        }
    }

    /**
     * Get form data as object
     */
    static getFormData(formId) {
        const form = document.getElementById(formId);
        if (!form) return null;
        
        const formData = new FormData(form);
        const data = {};
        
        // Handle regular inputs
        formData.forEach((value, key) => {
            data[key] = value;
        });
        
        // Handle checkboxes manually (they might not be in FormData if unchecked)
        form.querySelectorAll('input[type="checkbox"]').forEach(checkbox => {
            data[checkbox.id] = checkbox.checked;
        });
        
        // Convert number inputs
        form.querySelectorAll('input[type="number"]').forEach(input => {
            if (input.value && !isNaN(input.value)) {
                data[input.id] = parseFloat(input.value);
            }
        });
        
        return data;
    }

    /**
     * Set form data from object
     */
    static setFormData(formId, data) {
        const form = document.getElementById(formId);
        if (!form) return;
        
        Object.keys(data).forEach(key => {
            const element = form.querySelector(`#${key}`);
            if (element) {
                if (element.type === 'checkbox') {
                    element.checked = data[key];
                } else {
                    element.value = data[key] || '';
                }
            }
        });
    }

    /**
     * Validate form and show errors
     */
    static validateForm(formId, validationRules) {
        const form = document.getElementById(formId);
        if (!form) return false;
        
        // Clear previous error states
        form.querySelectorAll('.error').forEach(el => {
            el.classList.remove('error');
        });
        
        const data = this.getFormData(formId);
        const errors = [];
        
        Object.keys(validationRules).forEach(field => {
            const rules = validationRules[field];
            const value = data[field];
            
            if (rules.required && (!value || (typeof value === 'string' && value.trim() === ''))) {
                errors.push(`${rules.label} is required`);
                this.markFieldError(formId, field);
            }
            
            if (rules.min && value < rules.min) {
                errors.push(`${rules.label} must be at least ${rules.min}`);
                this.markFieldError(formId, field);
            }
            
            if (rules.max && value > rules.max) {
                errors.push(`${rules.label} must not exceed ${rules.max}`);
                this.markFieldError(formId, field);
            }
            
            if (rules.pattern && value && !rules.pattern.test(value)) {
                errors.push(`${rules.label} has invalid format`);
                this.markFieldError(formId, field);
            }
        });
        
        if (errors.length > 0) {
            this.showNotification('Validation Error', errors[0], 'error');
            return false;
        }
        
        return true;
    }

    /**
     * Mark field as having error
     */
    static markFieldError(formId, fieldId) {
        const form = document.getElementById(formId);
        const field = form.querySelector(`#${fieldId}`);
        if (field) {
            field.classList.add('error');
        }
    }

    /**
     * Debounced search function
     */
    static createDebouncedSearch(searchFunction, delay = 300) {
        let timeout;
        return function(...args) {
            clearTimeout(timeout);
            timeout = setTimeout(() => searchFunction.apply(this, args), delay);
        };
    }

    /**
     * Format number with proper separators
     */
    static formatNumber(number) {
        return new Intl.NumberFormat().format(number);
    }

    /**
     * Create confirmation dialog
     */
    static async confirmAction(title, message, confirmText = 'Confirm', cancelText = 'Cancel') {
        return new Promise((resolve) => {
            const modal = document.createElement('div');
            modal.className = 'modal active';
            modal.innerHTML = `
                <div class="modal-content" style="max-width: 400px;">
                    <div class="modal-header">
                        <h3><i class="fas fa-question-circle"></i> ${title}</h3>
                    </div>
                    <div style="padding: 1.5rem;">
                        <p>${message}</p>
                        <div class="modal-actions" style="margin-top: 1.5rem;">
                            <button class="btn btn-secondary" onclick="resolveConfirmation(false)">
                                ${cancelText}
                            </button>
                            <button class="btn btn-danger" onclick="resolveConfirmation(true)">
                                ${confirmText}
                            </button>
                        </div>
                    </div>
                </div>
            `;
            
            document.body.appendChild(modal);
            
            window.resolveConfirmation = (result) => {
                document.body.removeChild(modal);
                delete window.resolveConfirmation;
                resolve(result);
            };
        });
    }

    /**
     * Show success message with action
     */
    static showSuccessWithAction(title, message, actionText, actionCallback) {
        const notificationId = this.showNotification(
            title, 
            `${message} <button class="btn btn-primary btn-sm" onclick="${actionCallback}" style="margin-left: 10px; padding: 5px 10px; font-size: 0.8rem;">${actionText}</button>`, 
            'success', 
            0 // Don't auto-hide
        );
        return notificationId;
    }

    /**
     * Update page title
     */
    static updatePageTitle(title) {
        document.title = `${title} - Restaurant Management`;
    }

    /**
     * Scroll to top of page
     */
    static scrollToTop() {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    /**
     * Check if element is in viewport
     */
    static isInViewport(element) {
        const rect = element.getBoundingClientRect();
        return (
            rect.top >= 0 &&
            rect.left >= 0 &&
            rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
            rect.right <= (window.innerWidth || document.documentElement.clientWidth)
        );
    }

    /**
     * Lazy load content when element comes into view
     */
    static setupLazyLoading(selector, loadFunction) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    loadFunction(entry.target);
                    observer.unobserve(entry.target);
                }
            });
        });
        
        document.querySelectorAll(selector).forEach(el => {
            observer.observe(el);
        });
    }
}

// Global functions for modal management
window.showModal = (modalId) => UI.showModal(modalId);
window.closeModal = (modalId) => UI.closeModal(modalId);

// Add CSS for error states
const errorStyles = document.createElement('style');
errorStyles.textContent = `
    .error {
        border-color: var(--danger-color) !important;
        box-shadow: 0 0 0 3px rgba(231, 76, 60, 0.1) !important;
    }
    
    .btn-sm {
        padding: 5px 10px;
        font-size: 0.8rem;
    }
    
    .pagination-ellipsis {
        padding: 10px 15px;
        color: var(--text-light);
    }
    
    @keyframes notificationSlideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(errorStyles);

// Export for use in other modules
window.UI = UI;
