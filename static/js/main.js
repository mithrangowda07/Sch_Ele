
/**
 * Main JavaScript utilities for Home Automation Error Injection System
 * Provides common functionality and utilities used across the application
 */

class HomeAutomationApp {
    constructor() {
        this.socket = null;
        this.isConnected = false;
        this.toastContainer = null;
        this.init();
    }

    /**
     * Initialize the application
     */
    init() {
        this.initSocketIO();
        this.initToastContainer();
        this.initEventListeners();
        this.updateTime();
        setInterval(() => this.updateTime(), 1000);
    }

    /**
     * Initialize Socket.IO connection
     */
    initSocketIO() {
        this.socket = io();

        this.socket.on('connect', () => {
            this.isConnected = true;
            this.updateConnectionStatus(true);
            this.showToast('Connected to server', 'success');
        });

        this.socket.on('disconnect', () => {
            this.isConnected = false;
            this.updateConnectionStatus(false);
            this.showToast('Disconnected from server', 'error');
        });

        this.socket.on('error_event', (data) => {
            this.handleErrorEvent(data);
        });

        this.socket.on('sensor_update', (data) => {
            this.handleSensorUpdate(data);
        });

        this.socket.on('cloud_update', (data) => {
            this.handleCloudUpdate(data);
        });
    }

    /**
     * Initialize toast notification container
     */
    initToastContainer() {
        this.toastContainer = document.createElement('div');
        this.toastContainer.id = 'toast-container';
        this.toastContainer.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 1000;
            pointer-events: none;
        `;
        document.body.appendChild(this.toastContainer);
    }

    /**
     * Initialize global event listeners
     */
    initEventListeners() {
        // Handle form submissions with loading states
        document.addEventListener('submit', (e) => {
            const form = e.target;
            if (form.classList.contains('ajax-form')) {
                e.preventDefault();
                this.handleAjaxForm(form);
            }
        });

        // Handle API calls with error handling
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('api-button')) {
                e.preventDefault();
                this.handleApiButton(e.target);
            }
        });

        // Handle tab switching
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('tab-button')) {
                this.switchTab(e.target);
            }
        });
    }

    /**
     * Update current time display
     */
    updateTime() {
        const timeElements = document.querySelectorAll('#current-time, .current-time');
        const now = new Date();
        const timeString = now.toLocaleTimeString();

        timeElements.forEach(el => {
            el.textContent = timeString;
        });
    }

    /**
     * Update connection status indicator
     */
    updateConnectionStatus(isConnected) {
        const indicators = document.querySelectorAll('.realtime-indicator');

        indicators.forEach(indicator => {
            if (isConnected) {
                indicator.classList.remove('disconnected');
                indicator.textContent = '🟢 Connected';
            } else {
                indicator.classList.add('disconnected');
                indicator.textContent = '🔴 Disconnected';
            }
        });
    }

    /**
     * Handle error events from WebSocket
     */
    handleErrorEvent(data) {
        // Update error statistics
        this.updateErrorStats();

        // Show toast notification
        this.showToast(`${data.component}: ${data.error_type}`, 'error');

        // Update UI elements
        this.highlightAffectedComponent(data.component);

        // Trigger custom event for other components to listen
        document.dispatchEvent(new CustomEvent('errorInjected', { detail: data }));
    }

    /**
     * Handle sensor update events
     */
    handleSensorUpdate(data) {
        const sensorElement = document.querySelector(`[data-sensor="${data.sensor}"]`);
        if (sensorElement) {
            const valueElement = sensorElement.querySelector('.sensor-value, .sensor-reading');
            if (valueElement) {
                valueElement.textContent = data.value;

                // Add update animation
                valueElement.style.animation = 'none';
                setTimeout(() => {
                    valueElement.style.animation = 'fadeIn 0.3s ease';
                }, 10);
            }

            // Update timestamp
            const timestampElement = sensorElement.querySelector('.sensor-timestamp');
            if (timestampElement) {
                timestampElement.textContent = new Date(data.timestamp).toLocaleTimeString();
            }

            // Remove offline class
            sensorElement.classList.remove('offline');
        }
    }

    /**
     * Handle cloud update events
     */
    handleCloudUpdate(data) {
        // Update cloud status indicators
        const cloudStatus = document.getElementById('cloud-status');
        if (cloudStatus) {
            cloudStatus.className = 'status-light';
        }
    }

    /**
     * Highlight affected component during error
     */
    highlightAffectedComponent(component) {
        const componentElements = document.querySelectorAll(`[data-component="${component}"]`);

        componentElements.forEach(element => {
            element.classList.add('error-highlight');
            setTimeout(() => {
                element.classList.remove('error-highlight');
            }, 3000);
        });
    }

    /**
     * Show toast notification
     */
    showToast(message, type = 'info', duration = 3000) {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `
            <div class="toast-content">
                <div class="toast-message">${message}</div>
                <button class="toast-close" onclick="this.parentElement.parentElement.remove()">&times;</button>
            </div>
        `;

        // Add toast styles if not already added
        if (!document.getElementById('toast-styles')) {
            const styles = document.createElement('style');
            styles.id = 'toast-styles';
            styles.textContent = `
                .toast {
                    background: var(--primary-color);
                    color: white;
                    padding: 12px 16px;
                    margin-bottom: 10px;
                    border-radius: 6px;
                    border-left: 4px solid var(--secondary-color);
                    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
                    animation: slideInRight 0.3s ease;
                    pointer-events: all;
                    max-width: 300px;
                }
                .toast.success { border-left-color: var(--success-color); }
                .toast.error { border-left-color: var(--error-color); }
                .toast.warning { border-left-color: var(--warning-color); }
                .toast-content { display: flex; justify-content: space-between; align-items: center; }
                .toast-message { flex: 1; font-size: 14px; }
                .toast-close { 
                    background: none; border: none; color: white; 
                    font-size: 18px; cursor: pointer; padding: 0 0 0 10px;
                }
                @keyframes slideInRight {
                    from { transform: translateX(100%); opacity: 0; }
                    to { transform: translateX(0); opacity: 1; }
                }
            `;
            document.head.appendChild(styles);
        }

        this.toastContainer.appendChild(toast);

        // Auto remove after duration
        if (duration > 0) {
            setTimeout(() => {
                if (toast.parentElement) {
                    toast.remove();
                }
            }, duration);
        }
    }

    /**
     * Handle AJAX form submissions
     */
    async handleAjaxForm(form) {
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());

        // Add loading state
        const submitButton = form.querySelector('button[type="submit"]');
        const originalText = submitButton.textContent;
        submitButton.textContent = 'Loading...';
        submitButton.disabled = true;

        try {
            const response = await fetch(form.action, {
                method: form.method || 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (response.ok && result.success !== false) {
                this.showToast('Operation completed successfully', 'success');
                // Trigger form success event
                form.dispatchEvent(new CustomEvent('formSuccess', { detail: result }));
            } else {
                this.showToast(result.error || 'Operation failed', 'error');
            }
        } catch (error) {
            this.showToast('Network error occurred', 'error');
            console.error('Form submission error:', error);
        } finally {
            // Remove loading state
            submitButton.textContent = originalText;
            submitButton.disabled = false;
        }
    }

    /**
     * Handle API button clicks
     */
    async handleApiButton(button) {
        const url = button.dataset.url;
        const method = button.dataset.method || 'GET';
        const data = button.dataset.data ? JSON.parse(button.dataset.data) : null;

        // Add loading state
        const originalText = button.textContent;
        button.textContent = 'Loading...';
        button.disabled = true;

        try {
            const options = {
                method,
                headers: {
                    'Content-Type': 'application/json',
                }
            };

            if (data && method !== 'GET') {
                options.body = JSON.stringify(data);
            }

            const response = await fetch(url, options);
            const result = await response.json();

            if (response.ok && result.success !== false) {
                this.showToast('Operation completed successfully', 'success');
                // Trigger button success event
                button.dispatchEvent(new CustomEvent('buttonSuccess', { detail: result }));
            } else {
                this.showToast(result.error || 'Operation failed', 'error');
            }
        } catch (error) {
            this.showToast('Network error occurred', 'error');
            console.error('API button error:', error);
        } finally {
            // Remove loading state
            button.textContent = originalText;
            button.disabled = false;
        }
    }

    /**
     * Switch between tabs
     */
    switchTab(tabButton) {
        const tabContainer = tabButton.closest('.tab-container');
        if (!tabContainer) return;

        const tabId = tabButton.dataset.tab;

        // Update tab buttons
        tabContainer.querySelectorAll('.tab-button').forEach(btn => {
            btn.classList.remove('active');
        });
        tabButton.classList.add('active');

        // Update tab content
        tabContainer.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });

        const targetContent = tabContainer.querySelector(`[data-tab-content="${tabId}"]`);
        if (targetContent) {
            targetContent.classList.add('active');
        }
    }

    /**
     * Update error statistics
     */
    async updateErrorStats() {
        try {
            const response = await fetch('/api/stats/errors');
            const stats = await response.json();

            // Update category stats
            const categoryMap = {
                'Sensor Errors': 'sensor-errors',
                'Communication Errors': 'comm-errors',
                'System Errors': 'system-errors',
                'UI/User Errors': 'ui-errors'
            };

            let total = 0;
            stats.category_stats.forEach(stat => {
                total += stat.count;
                const elementId = categoryMap[stat.error_category];
                if (elementId) {
                    const element = document.getElementById(elementId);
                    if (element) {
                        element.textContent = stat.count;
                    }
                }
            });

            // Update total
            const totalElement = document.getElementById('total-errors');
            if (totalElement) {
                totalElement.textContent = total;
            }

        } catch (error) {
            console.error('Error updating statistics:', error);
        }
    }

    /**
     * Format timestamp for display
     */
    formatTimestamp(timestamp) {
        const date = new Date(timestamp);
        return date.toLocaleString();
    }

    /**
     * Debounce function for performance optimization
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
    }

    /**
     * Throttle function for performance optimization
     */
    throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        }
    }

    /**
     * Utility function to make API calls
     */
    async apiCall(url, options = {}) {
        const defaultOptions = {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            }
        };

        const finalOptions = { ...defaultOptions, ...options };

        try {
            const response = await fetch(url, finalOptions);

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                return await response.json();
            } else {
                return await response.text();
            }
        } catch (error) {
            console.error('API call failed:', error);
            throw error;
        }
    }

    /**
     * Load events from API
     */
    async loadEvents(eventType, limit = 50, offset = 0) {
        try {
            const url = `/api/events/${eventType}?limit=${limit}&offset=${offset}`;
            return await this.apiCall(url);
        } catch (error) {
            this.showToast('Failed to load events', 'error');
            return { events: [], count: 0 };
        }
    }

    /**
     * Export data
     */
    async exportData(format = 'json') {
        try {
            const url = `/api/export/ml-data?format=${format}`;

            if (format === 'csv') {
                // Trigger download
                window.open(url, '_blank');
                this.showToast('Export started', 'success');
            } else {
                const data = await this.apiCall(url);
                // Handle JSON export
                const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
                const downloadUrl = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = downloadUrl;
                a.download = 'ml_training_data.json';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(downloadUrl);

                this.showToast('Export completed', 'success');
            }
        } catch (error) {
            this.showToast('Export failed', 'error');
        }
    }
}

// Utility functions for common operations
const Utils = {
    /**
     * Parse sensor value to numeric
     */
    parseSensorValue(value) {
        if (!value) return null;
        const match = value.toString().match(/(\d+\.?\d*)/);
        return match ? parseFloat(match[1]) : null;
    },

    /**
     * Get sensor type from component name
     */
    getSensorType(component) {
        const sensorTypes = {
            'temperature': { icon: '🌡️', unit: '°C' },
            'humidity': { icon: '💧', unit: '%' },
            'light': { icon: '💡', unit: 'lux' },
            'gas': { icon: '⚗️', unit: 'ppm' },
            'motion': { icon: '🏃', unit: '' }
        };

        return sensorTypes[component] || { icon: '📊', unit: '' };
    },

    /**
     * Format error severity for display
     */
    formatSeverity(severity) {
        const severityConfig = {
            'Low': { class: 'success', icon: '🟢' },
            'Medium': { class: 'warning', icon: '🟡' },
            'High': { class: 'error', icon: '🔴' },
            'Critical': { class: 'error', icon: '🚨' }
        };

        return severityConfig[severity] || { class: 'info', icon: '📊' };
    },

    /**
     * Calculate time ago
     */
    timeAgo(timestamp) {
        const now = new Date();
        const time = new Date(timestamp);
        const diff = now - time;

        const seconds = Math.floor(diff / 1000);
        const minutes = Math.floor(seconds / 60);
        const hours = Math.floor(minutes / 60);
        const days = Math.floor(hours / 24);

        if (days > 0) return `${days} day${days > 1 ? 's' : ''} ago`;
        if (hours > 0) return `${hours} hour${hours > 1 ? 's' : ''} ago`;
        if (minutes > 0) return `${minutes} minute${minutes > 1 ? 's' : ''} ago`;
        return `${seconds} second${seconds !== 1 ? 's' : ''} ago`;
    }
};

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.homeAutomationApp = new HomeAutomationApp();
});

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { HomeAutomationApp, Utils };
}
