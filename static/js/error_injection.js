
/**
 * Error Injection Management JavaScript
 * Handles error injection configuration, manual injection, and monitoring
 */

class ErrorInjectionManager {
    constructor() {
        this.config = {
            enabled: false,
            strategy: 'random',
            probability: 5, // percentage
            duration: 5, // seconds
            selectedCategory: '',
            selectedSubcategory: '',
            selectedType: '',
            selectedReason: ''
        };

        this.errorCategories = {};
        this.errorReasons = [];
        this.injectionHistory = [];

        this.init();
    }

    /**
     * Initialize error injection manager
     */
    init() {
        this.loadErrorCategories();
        this.initializeEventListeners();
        this.loadInjectionConfig();
        this.startMonitoring();
    }

    /**
     * Load error categories from global variable or API
     */
    loadErrorCategories() {
        // Try to get from global variable first (set by template)
        if (window.errorCategories) {
            this.errorCategories = window.errorCategories;
        } else {
            // Fallback to default structure
            this.errorCategories = {
                'Sensor Errors': {
                    'Hardware Faults': ['Complete Sensor Failure', 'Bias/Drift Error', 'Random Noise', 'Precision Degradation'],
                    'Data Quality Issues': ['Missing Data', 'Outlier Values', 'Stuck Values']
                },
                'Communication Errors': {
                    'Network Issues': ['Connection Timeout', 'Packet Loss', 'Connection Drops'],
                    'Protocol Errors': ['Malformed Requests', 'Authentication Failures', 'Rate Limiting']
                },
                'System Errors': {
                    'Resource Issues': ['Memory Exhaustion', 'CPU Overload', 'Storage Full'],
                    'Service Failures': ['Database Connection Failed', 'Service Unavailable', 'Configuration Errors']
                },
                'UI/User Errors': {
                    'Interface Issues': ['UI Render Failures', 'Invalid User Input', 'Session Expired'],
                    'User Action Errors': ['Unauthorized Actions', 'Concurrent Modifications']
                }
            };
        }

        this.errorReasons = [
            'Hardware malfunction', 'Network congestion', 'Memory leak',
            'User error', 'Configuration issue', 'Environmental interference',
            'Component aging', 'Power supply issues', 'Software bugs',
            'External service failure', 'Resource exhaustion'
        ];

        this.populateDropdowns();
    }

    /**
     * Initialize event listeners
     */
    initializeEventListeners() {
        // Error injection toggle
        const injectionToggle = document.getElementById('injection-toggle');
        if (injectionToggle) {
            injectionToggle.addEventListener('change', (e) => {
                this.toggleInjection(e.target.checked);
            });
        }

        // Strategy selection
        const strategySelect = document.getElementById('injection-strategy');
        if (strategySelect) {
            strategySelect.addEventListener('change', (e) => {
                this.updateStrategy(e.target.value);
            });
        }

        // Probability slider
        const probabilitySlider = document.getElementById('error-probability');
        if (probabilitySlider) {
            probabilitySlider.addEventListener('input', (e) => {
                this.updateProbability(e.target.value);
            });
        }

        // Duration input
        const durationInput = document.getElementById('error-duration');
        if (durationInput) {
            durationInput.addEventListener('change', (e) => {
                this.config.duration = parseInt(e.target.value);
            });
        }

        // Category dropdown
        const categorySelect = document.getElementById('error-category');
        if (categorySelect) {
            categorySelect.addEventListener('change', (e) => {
                this.updateSubcategories(e.target.value);
            });
        }

        // Subcategory dropdown
        const subcategorySelect = document.getElementById('error-subcategory');
        if (subcategorySelect) {
            subcategorySelect.addEventListener('change', (e) => {
                this.updateErrorTypes(e.target.value);
            });
        }

        // Manual injection button
        const manualInjectButton = document.getElementById('manual-inject-btn');
        if (manualInjectButton) {
            manualInjectButton.addEventListener('click', () => {
                this.manualInjectError();
            });
        }

        // Quick injection buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('quick-inject')) {
                this.quickInject(e.target.dataset);
            }
        });

        // Configuration export/import
        const exportButton = document.getElementById('export-config');
        if (exportButton) {
            exportButton.addEventListener('click', () => this.exportConfiguration());
        }

        const importButton = document.getElementById('import-config');
        if (importButton) {
            importButton.addEventListener('change', (e) => this.importConfiguration(e));
        }

        // Listen to error events for history
        document.addEventListener('errorInjected', (e) => {
            this.addToHistory(e.detail);
        });
    }

    /**
     * Populate dropdown menus
     */
    populateDropdowns() {
        this.populateCategoryDropdown();
        this.populateReasonDropdown();
        this.populateComponentDropdown();
    }

    /**
     * Populate category dropdown
     */
    populateCategoryDropdown() {
        const categorySelect = document.getElementById('error-category');
        if (!categorySelect) return;

        categorySelect.innerHTML = '<option value="">Select Category</option>';

        Object.keys(this.errorCategories).forEach(category => {
            const option = document.createElement('option');
            option.value = category;
            option.textContent = category;
            categorySelect.appendChild(option);
        });
    }

    /**
     * Populate reason dropdown
     */
    populateReasonDropdown() {
        const reasonSelect = document.getElementById('error-reason');
        if (!reasonSelect) return;

        reasonSelect.innerHTML = '<option value="">Select Reason</option>';

        this.errorReasons.forEach(reason => {
            const option = document.createElement('option');
            option.value = reason;
            option.textContent = reason;
            reasonSelect.appendChild(option);
        });
    }

    /**
     * Populate component dropdown
     */
    populateComponentDropdown() {
        const componentSelect = document.getElementById('error-component');
        if (!componentSelect) return;

        const components = [
            'temperature', 'humidity', 'light', 'gas', 'motion',
            'network', 'system', 'ui', 'cloud'
        ];

        componentSelect.innerHTML = '<option value="">Auto-select</option>';

        components.forEach(component => {
            const option = document.createElement('option');
            option.value = component;
            option.textContent = component.charAt(0).toUpperCase() + component.slice(1);
            componentSelect.appendChild(option);
        });
    }

    /**
     * Update subcategories based on selected category
     */
    updateSubcategories(category) {
        this.config.selectedCategory = category;

        const subcategorySelect = document.getElementById('error-subcategory');
        if (!subcategorySelect) return;

        subcategorySelect.innerHTML = '<option value="">Select Subcategory</option>';

        if (category && this.errorCategories[category]) {
            Object.keys(this.errorCategories[category]).forEach(subcategory => {
                const option = document.createElement('option');
                option.value = subcategory;
                option.textContent = subcategory;
                subcategorySelect.appendChild(option);
            });
        }

        // Clear error types
        const errorTypeSelect = document.getElementById('error-type');
        if (errorTypeSelect) {
            errorTypeSelect.innerHTML = '<option value="">Select Error Type</option>';
        }
    }

    /**
     * Update error types based on selected subcategory
     */
    updateErrorTypes(subcategory) {
        this.config.selectedSubcategory = subcategory;

        const errorTypeSelect = document.getElementById('error-type');
        if (!errorTypeSelect) return;

        errorTypeSelect.innerHTML = '<option value="">Select Error Type</option>';

        const category = this.config.selectedCategory;
        if (category && subcategory && this.errorCategories[category][subcategory]) {
            this.errorCategories[category][subcategory].forEach(errorType => {
                const option = document.createElement('option');
                option.value = errorType;
                option.textContent = errorType;
                errorTypeSelect.appendChild(option);
            });
        }
    }

    /**
     * Load injection configuration from server
     */
    async loadInjectionConfig() {
        try {
            const response = await fetch('/api/error-injection/config');
            if (response.ok) {
                const config = await response.json();
                this.updateConfigUI(config);
            }
        } catch (error) {
            console.error('Failed to load injection config:', error);
        }
    }

    /**
     * Update UI with configuration
     */
    updateConfigUI(config) {
        // Update toggle
        const toggle = document.getElementById('injection-toggle');
        if (toggle) {
            toggle.checked = config.enabled;
        }

        // Update strategy
        const strategy = document.getElementById('injection-strategy');
        if (strategy) {
            strategy.value = config.strategy;
        }

        // Update probability
        const probability = document.getElementById('error-probability');
        const probabilityDisplay = document.getElementById('probability-display');
        if (probability) {
            probability.value = config.probability * 100; // Convert to percentage
            if (probabilityDisplay) {
                probabilityDisplay.textContent = `${(config.probability * 100).toFixed(1)}%`;
            }
        }

        // Update status indicator
        this.updateInjectionStatus(config.enabled);
    }

    /**
     * Toggle error injection
     */
    async toggleInjection(enabled) {
        try {
            const response = await fetch('/api/error-injection/toggle', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ enabled })
            });

            const result = await response.json();

            if (response.ok) {
                this.config.enabled = result.enabled;
                this.updateInjectionStatus(result.enabled);

                const message = result.enabled ? 
                    'Error injection enabled' : 'Error injection disabled';
                const type = result.enabled ? 'warning' : 'success';

                window.homeAutomationApp.showToast(message, type);
            } else {
                window.homeAutomationApp.showToast(result.error, 'error');
                // Reset toggle state
                const toggle = document.getElementById('injection-toggle');
                if (toggle) {
                    toggle.checked = this.config.enabled;
                }
            }
        } catch (error) {
            console.error('Failed to toggle injection:', error);
            window.homeAutomationApp.showToast('Failed to toggle injection', 'error');
        }
    }

    /**
     * Update injection strategy
     */
    async updateStrategy(strategy) {
        try {
            const response = await fetch('/api/error-injection/config', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ strategy })
            });

            if (response.ok) {
                this.config.strategy = strategy;
                window.homeAutomationApp.showToast('Strategy updated', 'success');
                this.updateStrategyInfo(strategy);
            }
        } catch (error) {
            console.error('Failed to update strategy:', error);
        }
    }

    /**
     * Update probability setting
     */
    updateProbability(value) {
        this.config.probability = parseFloat(value);

        // Update display
        const display = document.getElementById('probability-display');
        if (display) {
            display.textContent = `${value}%`;
        }

        // Debounce API call
        clearTimeout(this.probabilityTimeout);
        this.probabilityTimeout = setTimeout(() => {
            this.saveProbability();
        }, 500);
    }

    /**
     * Save probability to server
     */
    async saveProbability() {
        try {
            const response = await fetch('/api/error-injection/config', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ 
                    probability: this.config.probability / 100 // Convert to decimal
                })
            });

            if (!response.ok) {
                console.error('Failed to save probability');
            }
        } catch (error) {
            console.error('Failed to save probability:', error);
        }
    }

    /**
     * Manual error injection
     */
    async manualInjectError() {
        const category = document.getElementById('error-category')?.value;
        const subcategory = document.getElementById('error-subcategory')?.value;
        const errorType = document.getElementById('error-type')?.value;
        const reason = document.getElementById('error-reason')?.value;
        const component = document.getElementById('error-component')?.value || 'manual';
        const severity = document.getElementById('error-severity')?.value || 'Medium';

        if (!category || !subcategory || !errorType || !reason) {
            window.homeAutomationApp.showToast('Please select all error parameters', 'warning');
            return;
        }

        const errorData = {
            error_category: category,
            error_subcategory: subcategory,
            error_type: errorType,
            error_reason: reason,
            component: component,
            severity: severity,
            duration: this.config.duration,
            manual: true
        };

        try {
            const response = await fetch('/api/error-injection/inject', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(errorData)
            });

            const result = await response.json();

            if (response.ok) {
                window.homeAutomationApp.showToast('Error injected successfully', 'success');
                this.addToHistory({
                    ...errorData,
                    timestamp: new Date().toISOString(),
                    injection_id: result.injection_id
                });
                this.updateInjectionStats();
            } else {
                window.homeAutomationApp.showToast(result.error, 'error');
            }
        } catch (error) {
            console.error('Manual injection failed:', error);
            window.homeAutomationApp.showToast('Injection failed', 'error');
        }
    }

    /**
     * Quick inject predefined error scenarios
     */
    quickInject(dataset) {
        const scenarios = {
            'sensor-failure': {
                category: 'Sensor Errors',
                subcategory: 'Hardware Faults',
                type: 'Complete Sensor Failure',
                reason: 'Hardware malfunction',
                component: 'temperature'
            },
            'network-timeout': {
                category: 'Communication Errors',
                subcategory: 'Network Issues',
                type: 'Connection Timeout',
                reason: 'Network congestion',
                component: 'network'
            },
            'memory-exhaustion': {
                category: 'System Errors',
                subcategory: 'Resource Issues',
                type: 'Memory Exhaustion',
                reason: 'Memory leak',
                component: 'system'
            }
        };

        const scenario = scenarios[dataset.scenario];
        if (!scenario) return;

        // Auto-fill form
        document.getElementById('error-category').value = scenario.category;
        this.updateSubcategories(scenario.category);

        setTimeout(() => {
            document.getElementById('error-subcategory').value = scenario.subcategory;
            this.updateErrorTypes(scenario.subcategory);

            setTimeout(() => {
                document.getElementById('error-type').value = scenario.type;
                document.getElementById('error-reason').value = scenario.reason;
                document.getElementById('error-component').value = scenario.component;

                // Auto-inject if enabled
                if (dataset.autoInject === 'true') {
                    this.manualInjectError();
                }
            }, 100);
        }, 100);
    }

    /**
     * Update injection status display
     */
    updateInjectionStatus(enabled) {
        const statusElements = document.querySelectorAll('.injection-status-indicator');
        const statusText = document.getElementById('injection-status-text');

        statusElements.forEach(element => {
            if (enabled) {
                element.classList.remove('inactive');
                element.classList.add('active');
            } else {
                element.classList.remove('active');
                element.classList.add('inactive');
            }
        });

        if (statusText) {
            statusText.textContent = enabled ? 'ACTIVE' : 'INACTIVE';
            statusText.className = `injection-status ${enabled ? 'active' : 'inactive'}`;
        }

        // Update main injection button
        const mainButton = document.getElementById('main-injection-toggle');
        if (mainButton) {
            mainButton.textContent = enabled ? 'Stop Injection' : 'Start Injection';
            mainButton.className = `btn ${enabled ? 'btn-error' : 'btn-success'} btn-large`;
        }
    }

    /**
     * Update strategy information display
     */
    updateStrategyInfo(strategy) {
        const infoElement = document.getElementById('strategy-info');
        if (!infoElement) return;

        const strategyInfo = {
            'random': {
                description: 'Injects errors at random intervals with configurable probability',
                icon: '🎲',
                characteristics: ['Unpredictable timing', 'Broad coverage', 'Realistic scenarios']
            },
            'scheduled': {
                description: 'Injects errors at predetermined times and intervals',
                icon: '⏰',
                characteristics: ['Predictable patterns', 'Controlled testing', 'Reproducible results']
            },
            'conditional': {
                description: 'Injects errors based on system conditions and load',
                icon: '🎯',
                characteristics: ['Context-aware', 'Peak hour focus', 'Realistic conditions']
            }
        };

        const info = strategyInfo[strategy];
        if (info) {
            infoElement.innerHTML = `
                <div class="strategy-info-content">
                    <div class="strategy-icon">${info.icon}</div>
                    <div class="strategy-details">
                        <div class="strategy-description">${info.description}</div>
                        <div class="strategy-characteristics">
                            ${info.characteristics.map(char => `<span class="characteristic-tag">${char}</span>`).join('')}
                        </div>
                    </div>
                </div>
            `;
        }
    }

    /**
     * Add error to injection history
     */
    addToHistory(errorData) {
        this.injectionHistory.unshift({
            ...errorData,
            timestamp: errorData.timestamp || new Date().toISOString()
        });

        // Keep only last 50 entries
        if (this.injectionHistory.length > 50) {
            this.injectionHistory = this.injectionHistory.slice(0, 50);
        }

        this.updateHistoryDisplay();
    }

    /**
     * Update injection history display
     */
    updateHistoryDisplay() {
        const historyContainer = document.getElementById('injection-history');
        if (!historyContainer) return;

        historyContainer.innerHTML = '';

        this.injectionHistory.slice(0, 10).forEach(item => {
            const historyItem = document.createElement('div');
            historyItem.className = 'history-item';

            const timeAgo = Utils.timeAgo(item.timestamp);
            const severityConfig = Utils.formatSeverity(item.severity || 'Medium');

            historyItem.innerHTML = `
                <div class="history-time">${timeAgo}</div>
                <div class="history-details">
                    <div class="history-type">
                        ${severityConfig.icon} ${item.error_type}
                    </div>
                    <div class="history-component">
                        Component: ${item.component}
                    </div>
                    <div class="history-reason">
                        ${item.error_reason}
                    </div>
                </div>
            `;

            historyContainer.appendChild(historyItem);
        });
    }

    /**
     * Update injection statistics
     */
    async updateInjectionStats() {
        const statsContainer = document.getElementById('injection-stats');
        if (!statsContainer) return;

        try {
            const response = await fetch('/api/stats/errors');
            const stats = await response.json();

            const totalInjected = this.injectionHistory.length;
            const recentInjected = this.injectionHistory.filter(item => 
                new Date(item.timestamp) > new Date(Date.now() - 3600000) // Last hour
            ).length;

            statsContainer.innerHTML = `
                <div class="stat-item">
                    <div class="stat-value">${totalInjected}</div>
                    <div class="stat-label">Total Injected</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">${recentInjected}</div>
                    <div class="stat-label">Last Hour</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">${stats.category_stats?.length || 0}</div>
                    <div class="stat-label">Categories</div>
                </div>
            `;
        } catch (error) {
            console.error('Failed to update injection stats:', error);
        }
    }

    /**
     * Export configuration
     */
    exportConfiguration() {
        const config = {
            ...this.config,
            timestamp: new Date().toISOString(),
            version: '1.0'
        };

        const blob = new Blob([JSON.stringify(config, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);

        const a = document.createElement('a');
        a.href = url;
        a.download = 'error_injection_config.json';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);

        URL.revokeObjectURL(url);
        window.homeAutomationApp.showToast('Configuration exported', 'success');
    }

    /**
     * Import configuration
     */
    importConfiguration(event) {
        const file = event.target.files[0];
        if (!file) return;

        const reader = new FileReader();
        reader.onload = (e) => {
            try {
                const config = JSON.parse(e.target.result);
                this.applyImportedConfig(config);
                window.homeAutomationApp.showToast('Configuration imported', 'success');
            } catch (error) {
                console.error('Failed to import configuration:', error);
                window.homeAutomationApp.showToast('Failed to import configuration', 'error');
            }
        };
        reader.readAsText(file);
    }

    /**
     * Apply imported configuration
     */
    applyImportedConfig(config) {
        // Update internal config
        this.config = { ...this.config, ...config };

        // Update UI
        this.updateConfigUI(this.config);

        // Save to server
        this.saveConfiguration();
    }

    /**
     * Save configuration to server
     */
    async saveConfiguration() {
        try {
            await fetch('/api/error-injection/config', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(this.config)
            });
        } catch (error) {
            console.error('Failed to save configuration:', error);
        }
    }

    /**
     * Start monitoring for automatic updates
     */
    startMonitoring() {
        // Update injection stats every 30 seconds
        setInterval(() => {
            this.updateInjectionStats();
        }, 30000);

        // Listen for WebSocket updates
        if (window.homeAutomationApp?.socket) {
            window.homeAutomationApp.socket.on('injection_status_changed', (data) => {
                this.updateInjectionStatus(data.enabled);
            });
        }
    }
}

// Initialize error injection manager when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    // Wait for main app to initialize first
    setTimeout(() => {
        window.errorInjectionManager = new ErrorInjectionManager();
    }, 100);
});
