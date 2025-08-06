
/**
 * Dashboard-specific JavaScript functionality
 * Handles sensor monitoring, real-time updates, and dashboard interactions
 */

class DashboardManager {
    constructor() {
        this.sensors = new Map();
        this.updateInterval = null;
        this.eventLogVisible = 'error'; // 'normal', 'error', 'all'
        this.init();
    }

    /**
     * Initialize dashboard
     */
    init() {
        this.initializeEventListeners();
        this.loadInitialData();
        this.startRealTimeUpdates();
        this.setupEventFilters();
    }

    /**
     * Setup event listeners specific to dashboard
     */
    initializeEventListeners() {
        // Sensor toggle buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('sensor-toggle')) {
                this.toggleSensor(e.target.dataset.sensor);
            }
        });

        // Event log filter buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('event-filter')) {
                this.filterEvents(e.target.dataset.filter);
            }
        });

        // Refresh buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('refresh-data')) {
                this.refreshDashboard();
            }
        });

        // Export buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('export-data')) {
                const format = e.target.dataset.format || 'json';
                window.homeAutomationApp.exportData(format);
            }
        });

        // Listen to custom events from main app
        document.addEventListener('errorInjected', (e) => {
            this.handleErrorInjected(e.detail);
        });

        // WebSocket event handlers
        if (window.homeAutomationApp && window.homeAutomationApp.socket) {
            const socket = window.homeAutomationApp.socket;

            socket.on('dashboard_data', (data) => {
                this.updateDashboardData(data);
            });

            socket.on('error_stats', (data) => {
                this.updateErrorStats(data);
            });
        }
    }

    /**
     * Load initial dashboard data
     */
    async loadInitialData() {
        try {
            // Load sensor data
            await this.loadSensorData();

            // Load recent events
            await this.loadEvents();

            // Load error statistics
            await this.loadErrorStatistics();

            console.log('Dashboard initialized successfully');
        } catch (error) {
            console.error('Failed to initialize dashboard:', error);
            window.homeAutomationApp.showToast('Failed to load dashboard data', 'error');
        }
    }

    /**
     * Load sensor data from API
     */
    async loadSensorData() {
        try {
            const response = await fetch('/api/dashboard_data');
            const sensors = await response.json();

            this.updateSensorDisplay(sensors);
        } catch (error) {
            console.error('Failed to load sensor data:', error);
        }
    }

    /**
     * Load events from API
     */
    async loadEvents() {
        try {
            const events = await window.homeAutomationApp.loadEvents(this.eventLogVisible, 20);
            this.displayEvents(events.events);
        } catch (error) {
            console.error('Failed to load events:', error);
        }
    }

    /**
     * Load error statistics
     */
    async loadErrorStatistics() {
        try {
            const response = await fetch('/api/stats/errors');
            const stats = await response.json();

            this.updateStatisticsDisplay(stats);
        } catch (error) {
            console.error('Failed to load error statistics:', error);
        }
    }

    /**
     * Update sensor display
     */
    updateSensorDisplay(sensorData) {
        const sensorsContainer = document.getElementById('sensors-container');
        if (!sensorsContainer) return;

        // Clear existing content
        sensorsContainer.innerHTML = '';

        sensorData.forEach(sensor => {
            const sensorCard = this.createSensorCard(sensor);
            sensorsContainer.appendChild(sensorCard);

            // Store sensor data
            this.sensors.set(sensor.key, sensor);
        });
    }

    /**
     * Create sensor card element
     */
    createSensorCard(sensor) {
        const card = document.createElement('div');
        const sensorInfo = Utils.getSensorType(sensor.key);
        const isOnline = sensor.on && sensor.value !== null;

        card.className = `sensor-card ${isOnline ? 'online' : 'offline'}`;
        card.dataset.sensor = sensor.key;
        card.dataset.component = sensor.key;

        card.innerHTML = `
            <div class="sensor-icon">
                ${sensorInfo.icon}
            </div>
            <div class="sensor-name">${sensor.label}</div>
            <div class="sensor-type">${sensor.key}</div>
            <div class="sensor-reading">
                ${isOnline ? sensor.value : 'Offline'}
            </div>
            <div class="sensor-timestamp">
                ${sensor.last_updated ? Utils.timeAgo(sensor.last_updated) : 'No data'}
            </div>
            <div class="sensor-controls">
                <button class="btn btn-small sensor-toggle" 
                        data-sensor="${sensor.key}">
                    ${sensor.on ? 'Turn Off' : 'Turn On'}
                </button>
            </div>
        `;

        return card;
    }

    /**
     * Update statistics display
     */
    updateStatisticsDisplay(stats) {
        // Update category statistics
        const categoryMap = {
            'Sensor Errors': 'sensor-errors-count',
            'Communication Errors': 'comm-errors-count',
            'System Errors': 'system-errors-count',
            'UI/User Errors': 'ui-errors-count'
        };

        let totalErrors = 0;
        stats.category_stats.forEach(stat => {
            totalErrors += stat.count;
            const elementId = categoryMap[stat.error_category];
            const element = document.getElementById(elementId);
            if (element) {
                element.textContent = stat.count;
                element.className = `stats-number ${stat.count > 0 ? 'error' : ''}`;
            }
        });

        // Update total errors
        const totalElement = document.getElementById('total-errors-count');
        if (totalElement) {
            totalElement.textContent = totalErrors;
            totalElement.className = `stats-number ${totalErrors > 0 ? 'error' : ''}`;
        }

        // Update severity distribution
        const severityContainer = document.getElementById('severity-stats');
        if (severityContainer && stats.severity_stats) {
            this.updateSeverityChart(stats.severity_stats);
        }

        // Update trend data
        if (stats.trend_data) {
            this.updateTrendChart(stats.trend_data);
        }
    }

    /**
     * Update severity statistics chart
     */
    updateSeverityChart(severityStats) {
        const container = document.getElementById('severity-chart');
        if (!container) return;

        container.innerHTML = '';

        const totalErrors = severityStats.reduce((sum, stat) => sum + stat.count, 0);

        severityStats.forEach(stat => {
            const percentage = totalErrors > 0 ? (stat.count / totalErrors) * 100 : 0;
            const severityConfig = Utils.formatSeverity(stat.severity);

            const bar = document.createElement('div');
            bar.className = 'severity-bar';
            bar.innerHTML = `
                <div class="severity-label">${stat.severity}</div>
                <div class="severity-progress">
                    <div class="progress-bar">
                        <div class="progress-fill ${severityConfig.class}" 
                             style="width: ${percentage}%"></div>
                    </div>
                </div>
                <div class="severity-count">${stat.count}</div>
            `;

            container.appendChild(bar);
        });
    }

    /**
     * Display events in timeline
     */
    displayEvents(events) {
        const eventsContainer = document.getElementById('events-timeline');
        if (!eventsContainer) return;

        eventsContainer.innerHTML = '';

        events.forEach(event => {
            const eventItem = this.createEventItem(event);
            eventsContainer.appendChild(eventItem);
        });
    }

    /**
     * Create event timeline item
     */
    createEventItem(event) {
        const item = document.createElement('div');
        const isError = event.error_category || event.label === 'error';
        const severity = event.severity || 'info';
        const severityConfig = Utils.formatSeverity(severity);

        item.className = `timeline-item ${isError ? 'error' : 'normal'}`;

        const timestamp = Utils.formatTimestamp(event.timestamp);
        const timeAgo = Utils.timeAgo(event.timestamp);

        let eventContent = '';
        if (isError) {
            eventContent = `
                <div class="timeline-event">
                    ${severityConfig.icon} Error: ${event.error_type || event.event_type}
                </div>
                <div class="timeline-details">
                    <strong>Component:</strong> ${event.component}<br>
                    <strong>Category:</strong> ${event.error_category}<br>
                    <strong>Reason:</strong> ${event.error_reason}<br>
                    <strong>Severity:</strong> ${event.severity}
                </div>
            `;
        } else {
            eventContent = `
                <div class="timeline-event">
                    ✅ Normal: ${event.event_type}
                </div>
                <div class="timeline-details">
                    <strong>Component:</strong> ${event.component}
                    ${event.value ? `<br><strong>Value:</strong> ${event.value}` : ''}
                </div>
            `;
        }

        item.innerHTML = `
            <div class="timeline-marker"></div>
            <div class="timeline-content">
                <div class="timeline-time" title="${timestamp}">${timeAgo}</div>
                ${eventContent}
            </div>
        `;

        return item;
    }

    /**
     * Start real-time updates
     */
    startRealTimeUpdates() {
        // Request initial data
        if (window.homeAutomationApp && window.homeAutomationApp.socket) {
            window.homeAutomationApp.socket.emit('request_dashboard_data');
            window.homeAutomationApp.socket.emit('request_error_stats');
        }

        // Set up periodic updates
        this.updateInterval = setInterval(() => {
            this.requestUpdates();
        }, 30000); // Update every 30 seconds
    }

    /**
     * Request updates from server
     */
    requestUpdates() {
        if (window.homeAutomationApp && window.homeAutomationApp.socket) {
            window.homeAutomationApp.socket.emit('request_dashboard_data');
            window.homeAutomationApp.socket.emit('request_error_stats');
        }
    }

    /**
     * Handle sensor toggle
     */
    async toggleSensor(sensorName) {
        try {
            const response = await fetch('/api/sensors/toggle', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ sensor: sensorName })
            });

            const result = await response.json();

            if (response.ok) {
                // Update sensor display
                const sensor = this.sensors.get(sensorName);
                if (sensor) {
                    sensor.on = result.on;
                    this.updateSensorCard(sensorName, sensor);
                }

                window.homeAutomationApp.showToast(
                    `Sensor ${sensorName} ${result.on ? 'enabled' : 'disabled'}`, 
                    'success'
                );
            } else {
                window.homeAutomationApp.showToast(result.error, 'error');
            }
        } catch (error) {
            console.error('Failed to toggle sensor:', error);
            window.homeAutomationApp.showToast('Failed to toggle sensor', 'error');
        }
    }

    /**
     * Update individual sensor card
     */
    updateSensorCard(sensorName, sensorData) {
        const card = document.querySelector(`[data-sensor="${sensorName}"]`);
        if (!card) return;

        const isOnline = sensorData.on && sensorData.value !== null;
        card.className = `sensor-card ${isOnline ? 'online' : 'offline'}`;

        const readingElement = card.querySelector('.sensor-reading');
        if (readingElement) {
            readingElement.textContent = isOnline ? sensorData.value : 'Offline';
        }

        const toggleButton = card.querySelector('.sensor-toggle');
        if (toggleButton) {
            toggleButton.textContent = sensorData.on ? 'Turn Off' : 'Turn On';
        }
    }

    /**
     * Filter events by type
     */
    filterEvents(filterType) {
        this.eventLogVisible = filterType;

        // Update button states
        document.querySelectorAll('.event-filter').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.filter === filterType);
        });

        // Reload events with new filter
        this.loadEvents();
    }

    /**
     * Setup event filters
     */
    setupEventFilters() {
        const filtersContainer = document.getElementById('event-filters');
        if (!filtersContainer) return;

        const filters = [
            { key: 'error', label: 'Error Events', class: 'btn-error' },
            { key: 'normal', label: 'Normal Events', class: 'btn-success' },
            { key: 'all', label: 'All Events', class: 'btn-secondary' }
        ];

        filters.forEach(filter => {
            const button = document.createElement('button');
            button.className = `btn ${filter.class} event-filter ${filter.key === this.eventLogVisible ? 'active' : ''}`;
            button.dataset.filter = filter.key;
            button.textContent = filter.label;

            filtersContainer.appendChild(button);
        });
    }

    /**
     * Handle error injected event
     */
    handleErrorInjected(errorData) {
        // Highlight affected sensor
        const sensorCard = document.querySelector(`[data-sensor="${errorData.component}"]`);
        if (sensorCard) {
            sensorCard.classList.add('error');
            setTimeout(() => {
                sensorCard.classList.remove('error');
            }, 5000);
        }

        // Add to events timeline if showing errors
        if (this.eventLogVisible === 'error' || this.eventLogVisible === 'all') {
            const eventsContainer = document.getElementById('events-timeline');
            if (eventsContainer) {
                const eventItem = this.createEventItem({
                    timestamp: errorData.timestamp,
                    error_category: errorData.error_category,
                    error_type: errorData.error_type,
                    error_reason: errorData.error_reason,
                    component: errorData.component,
                    severity: errorData.severity || 'Medium'
                });

                eventsContainer.insertBefore(eventItem, eventsContainer.firstChild);

                // Limit to 20 items
                while (eventsContainer.children.length > 20) {
                    eventsContainer.removeChild(eventsContainer.lastChild);
                }
            }
        }
    }

    /**
     * Update dashboard data from WebSocket
     */
    updateDashboardData(data) {
        data.forEach(sensor => {
            this.sensors.set(sensor.key, sensor);
            this.updateSensorCard(sensor.key, sensor);
        });
    }

    /**
     * Update error statistics from WebSocket
     */
    updateErrorStats(stats) {
        this.updateStatisticsDisplay({
            category_stats: stats.distribution,
            recent_errors: stats.recent_errors
        });
    }

    /**
     * Refresh entire dashboard
     */
    async refreshDashboard() {
        window.homeAutomationApp.showToast('Refreshing dashboard...', 'info');

        try {
            await this.loadInitialData();
            window.homeAutomationApp.showToast('Dashboard refreshed', 'success');
        } catch (error) {
            window.homeAutomationApp.showToast('Failed to refresh dashboard', 'error');
        }
    }

    /**
     * Cleanup when leaving dashboard
     */
    cleanup() {
        if (this.updateInterval) {
            clearInterval(this.updateInterval);
            this.updateInterval = null;
        }
    }
}

// Initialize dashboard manager when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    // Wait for main app to initialize first
    setTimeout(() => {
        window.dashboardManager = new DashboardManager();
    }, 100);
});

// Cleanup when leaving page
window.addEventListener('beforeunload', () => {
    if (window.dashboardManager) {
        window.dashboardManager.cleanup();
    }
});
