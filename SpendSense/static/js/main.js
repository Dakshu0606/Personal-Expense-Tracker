// Main JavaScript functionality for the expense tracker

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Auto-hide flash messages after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            if (alert && alert.parentNode) {
                const alertInstance = new bootstrap.Alert(alert);
                alertInstance.close();
            }
        }, 5000);
    });

    // Form validation helpers
    setupFormValidation();
    
    // Number formatting
    setupNumberFormatting();
});

function setupFormValidation() {
    // Add validation for amount inputs
    const amountInputs = document.querySelectorAll('input[name="amount"]');
    amountInputs.forEach(function(input) {
        input.addEventListener('blur', function() {
            const value = parseFloat(this.value);
            if (isNaN(value) || value <= 0) {
                this.classList.add('is-invalid');
                showValidationError(this, 'Please enter a valid amount greater than 0');
            } else {
                this.classList.remove('is-invalid');
                hideValidationError(this);
                // Format to 2 decimal places
                this.value = value.toFixed(2);
            }
        });
    });

    // Add validation for description inputs
    const descriptionInputs = document.querySelectorAll('input[name="description"]');
    descriptionInputs.forEach(function(input) {
        input.addEventListener('blur', function() {
            const value = this.value.trim();
            if (!value) {
                this.classList.add('is-invalid');
                showValidationError(this, 'Description is required');
            } else if (value.length > 200) {
                this.classList.add('is-invalid');
                showValidationError(this, 'Description must be less than 200 characters');
            } else {
                this.classList.remove('is-invalid');
                hideValidationError(this);
            }
        });
    });

    // Add validation for category selects
    const categorySelects = document.querySelectorAll('select[name="category"]');
    categorySelects.forEach(function(select) {
        select.addEventListener('change', function() {
            if (!this.value) {
                this.classList.add('is-invalid');
                showValidationError(this, 'Please select a category');
            } else {
                this.classList.remove('is-invalid');
                hideValidationError(this);
            }
        });
    });
}

function showValidationError(element, message) {
    // Remove existing error message
    hideValidationError(element);
    
    // Create error message element
    const errorDiv = document.createElement('div');
    errorDiv.className = 'invalid-feedback d-block';
    errorDiv.textContent = message;
    errorDiv.setAttribute('data-validation-error', 'true');
    
    // Insert error message after the input
    element.parentNode.appendChild(errorDiv);
}

function hideValidationError(element) {
    const errorElement = element.parentNode.querySelector('[data-validation-error="true"]');
    if (errorElement) {
        errorElement.remove();
    }
}

function setupNumberFormatting() {
    // Format currency displays
    const currencyElements = document.querySelectorAll('.currency');
    currencyElements.forEach(function(element) {
        const value = parseFloat(element.textContent.replace(/[^0-9.-]/g, ''));
        if (!isNaN(value)) {
            element.textContent = '$' + value.toFixed(2);
        }
    });
}

// Loading state management
function showLoading(element, text = 'Loading...') {
    if (element) {
        element.disabled = true;
        const originalText = element.textContent;
        element.setAttribute('data-original-text', originalText);
        element.innerHTML = `<i class="fas fa-spinner fa-spin me-1"></i>${text}`;
    }
}

function hideLoading(element) {
    if (element && element.hasAttribute('data-original-text')) {
        element.disabled = false;
        element.textContent = element.getAttribute('data-original-text');
        element.removeAttribute('data-original-text');
    }
}

// Utility functions
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

// Export functionality (could be extended for CSV export)
function exportData(data, filename) {
    // This is a placeholder for future export functionality
    console.log('Export functionality to be implemented', data, filename);
}

// Confirmation dialogs
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// Local storage helpers for user preferences
function saveUserPreference(key, value) {
    try {
        localStorage.setItem(`expenseTracker_${key}`, JSON.stringify(value));
    } catch (e) {
        console.warn('Could not save user preference:', e);
    }
}

function getUserPreference(key, defaultValue = null) {
    try {
        const value = localStorage.getItem(`expenseTracker_${key}`);
        return value ? JSON.parse(value) : defaultValue;
    } catch (e) {
        console.warn('Could not get user preference:', e);
        return defaultValue;
    }
}
