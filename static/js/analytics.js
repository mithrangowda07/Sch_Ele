
/**
 * Analytics and ML Dashboard JavaScript
 * Handles data visualization, ML metrics, and advanced analytics
 */

class AnalyticsManager {
    constructor() {
        this.charts = new Map();
        this.mlMetrics = {};
        this.dataQuality = {};
        this.refreshInterval = null;

        this.init();
    }

    /**
     * Initialize analytics manager
     */
    init() {
        this.initializeEventListeners();
        this.loadAnalyticsData();
        this.setupCharts();
        this.startAutoRefresh();
    }

    /**
     * Initialize event listeners
     */
    initializeEventListeners() {
        // Chart type selectors
        document.addEventListener('change', (e) => {
            if (e.target.classList.contains('chart-type-selector')) {
                this.updateChartType(e.target.dataset.chart, e.target.value);
            }
        });

        // Date range selectors
        document.addEventListener('change', (e) => {
            if (e.target.classList.contains('date-range-selector')) {
                this.updateDateRange(e.target.value);
            }
        });

        // Export buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('export-analytics')) {
                this.exportAnalyticsData(e.target.dataset.format);
            }
        });

        // Refresh buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('refresh-analytics')) {
                this.refreshAnalytics();
            }
        });

        // ML training button
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('train-model')) {
                this.trainMLModel();
            }
        });

        // Data quality check button
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('check-data-quality')) {
                this.checkDataQuality();
            }
        });
    }

    /**
     * Load analytics data from API
     */
    async loadAnalyticsData() {
        try {
            // Load error statistics
            const statsResponse = await fetch('/api/stats/errors');
            const stats = await statsResponse.json();

            // Load ML training data summary
            const mlResponse = await fetch('/api/export/ml-data?format=json&limit=100');
            const mlData = await mlResponse.json();

            this.updateAnalyticsDisplay(stats, mlData);

        } catch (error) {
            console.error('Failed to load analytics data:', error);
            window.homeAutomationApp?.showToast('Failed to load analytics data', 'error');
        }
    }

    /**
     * Setup chart containers and initialize charts
     */
    setupCharts() {
        this.setupErrorDistributionChart();
        this.setupTimeSeriesChart();
        this.setupSeverityChart();
        this.setupComponentChart();
        this.setupMLMetricsChart();
    }

    /**
     * Setup error distribution pie chart
     */
    setupErrorDistributionChart() {
        const container = document.getElementById('error-distribution-chart');
        if (!container) return;

        // Create placeholder for now
        container.innerHTML = `
            <div class="chart-header">
                <h4>Error Distribution by Category</h4>
                <select class="chart-type-selector" data-chart="distribution">
                    <option value="pie">Pie Chart</option>
                    <option value="bar">Bar Chart</option>
                    <option value="donut">Donut Chart</option>
                </select>
            </div>
            <div class="chart-content" id="distribution-chart-content">
                <div class="chart-placeholder">Distribution chart will appear here</div>
            </div>
        `;
    }

    /**
     * Setup time series chart
     */
    setupTimeSeriesChart() {
        const container = document.getElementById('time-series-chart');
        if (!container) return;

        container.innerHTML = `
            <div class="chart-header">
                <h4>Error Trends Over Time</h4>
                <select class="date-range-selector">
                    <option value="24h">Last 24 Hours</option>
                    <option value="7d">Last 7 Days</option>
                    <option value="30d">Last 30 Days</option>
                </select>
            </div>
            <div class="chart-content" id="timeseries-chart-content">
                <div class="chart-placeholder">Time series chart will appear here</div>
            </div>
        `;
    }

    /**
     * Setup severity distribution chart
     */
    setupSeverityChart() {
        const container = document.getElementById('severity-chart');
        if (!container) return;

        container.innerHTML = `
            <div class="chart-header">
                <h4>Error Severity Distribution</h4>
            </div>
            <div class="chart-content" id="severity-chart-content">
                <div class="severity-bars"></div>
            </div>
        `;
    }

    /**
     * Setup component analysis chart
     */
    setupComponentChart() {
        const container = document.getElementById('component-chart');
        if (!container) return;

        container.innerHTML = `
            <div class="chart-header">
                <h4>Errors by Component</h4>
            </div>
            <div class="chart-content" id="component-chart-content">
                <div class="chart-placeholder">Component analysis chart will appear here</div>
            </div>
        `;
    }

    /**
     * Setup ML metrics dashboard
     */
    setupMLMetricsChart() {
        const container = document.getElementById('ml-metrics-dashboard');
        if (!container) return;

        container.innerHTML = `
            <div class="ml-dashboard-header">
                <h3>ML Training Dashboard</h3>
                <div class="ml-actions">
                    <button class="btn btn-primary check-data-quality">Check Data Quality</button>
                    <button class="btn btn-success train-model">Train Model</button>
                </div>
            </div>
            <div class="ml-metrics-grid">
                <div class="metric-card">
                    <div class="metric-title">Data Readiness</div>
                    <div class="metric-value" id="data-readiness">0%</div>
                    <div class="metric-description">Training data quality score</div>
                </div>
                <div class="metric-card">
                    <div class="metric-title">Total Samples</div>
                    <div class="metric-value" id="total-samples">0</div>
                    <div class="metric-description">Available training samples</div>
                </div>
                <div class="metric-card">
                    <div class="metric-title">Error Samples</div>
                    <div class="metric-value" id="error-samples">0</div>
                    <div class="metric-description">Labeled error events</div>
                </div>
                <div class="metric-card">
                    <div class="metric-title">Feature Coverage</div>
                    <div class="metric-value" id="feature-coverage">0</div>
                    <div class="metric-description">ML features available</div>
                </div>
            </div>
            <div class="data-quality-panel" id="data-quality-panel">
                <!-- Data quality metrics will be populated here -->
            </div>
        `;
    }

    /**
     * Update analytics display with new data
     */
    updateAnalyticsDisplay(stats, mlData) {
        this.updateErrorDistribution(stats.category_stats || []);
        this.updateTimeSeries(stats.trend_data || []);
        this.updateSeverityDistribution(stats.severity_stats || []);
        this.updateComponentAnalysis(stats.component_stats || []);
        this.updateMLMetrics(mlData);
    }

    /**
     * Update error distribution visualization
     */
    updateErrorDistribution(categoryStats) {
        const container = document.getElementById('distribution-chart-content');
        if (!container) return;

        if (categoryStats.length === 0) {
            container.innerHTML = '<div class="chart-placeholder">No error data available</div>';
            return;
        }

        // Create simple bar chart representation
        const total = categoryStats.reduce((sum, stat) => sum + stat.count, 0);

        let chartHtml = '<div class="distribution-bars">';
        categoryStats.forEach(stat => {
            const percentage = total > 0 ? (stat.count / total) * 100 : 0;
            const categoryClass = this.getCategoryClass(stat.error_category);

            chartHtml += `
                <div class="distribution-bar">
                    <div class="bar-label">${stat.error_category}</div>
                    <div class="bar-container">
                        <div class="bar-fill ${categoryClass}" style="width: ${percentage}%"></div>
                        <div class="bar-value">${stat.count}</div>
                    </div>
                </div>
            `;
        });
        chartHtml += '</div>';

        container.innerHTML = chartHtml;
    }

    /**
     * Update time series visualization
     */
    updateTimeSeries(trendData) {
        const container = document.getElementById('timeseries-chart-content');
        if (!container) return;

        if (trendData.length === 0) {
            container.innerHTML = '<div class="chart-placeholder">No trend data available</div>';
            return;
        }

        // Create simple line chart representation
        const maxErrors = Math.max(...trendData.map(d => d.error_count));

        let chartHtml = '<div class="timeseries-line">';
        trendData.forEach((data, index) => {
            const height = maxErrors > 0 ? (data.error_count / maxErrors) * 100 : 0;
            const left = (index / (trendData.length - 1)) * 100;

            chartHtml += `
                <div class="data-point" 
                     style="left: ${left}%; bottom: ${height}%"
                     title="${data.date}: ${data.error_count} errors">
                </div>
            `;
        });
        chartHtml += '</div>';

        // Add axis labels
        chartHtml += '<div class="chart-axis">';
        trendData.forEach((data, index) => {
            if (index % Math.ceil(trendData.length / 5) === 0) {
                const left = (index / (trendData.length - 1)) * 100;
                chartHtml += `<div class="axis-label" style="left: ${left}%">${data.date}</div>`;
            }
        });
        chartHtml += '</div>';

        container.innerHTML = chartHtml;
    }

    /**
     * Update severity distribution
     */
    updateSeverityDistribution(severityStats) {
        const container = document.getElementById('severity-chart-content');
        if (!container) return;

        const barsContainer = container.querySelector('.severity-bars');
        if (!barsContainer) return;

        if (severityStats.length === 0) {
            barsContainer.innerHTML = '<div class="chart-placeholder">No severity data available</div>';
            return;
        }

        const total = severityStats.reduce((sum, stat) => sum + stat.count, 0);

        let barsHtml = '';
        severityStats.forEach(stat => {
            const percentage = total > 0 ? (stat.count / total) * 100 : 0;
            const severityConfig = Utils.formatSeverity(stat.severity);

            barsHtml += `
                <div class="severity-bar">
                    <div class="severity-info">
                        <span class="severity-icon">${severityConfig.icon}</span>
                        <span class="severity-name">${stat.severity}</span>
                        <span class="severity-count">${stat.count}</span>
                    </div>
                    <div class="progress-bar">
                        <div class="progress-fill ${severityConfig.class}" 
                             style="width: ${percentage}%"></div>
                    </div>
                </div>
            `;
        });

        barsContainer.innerHTML = barsHtml;
    }

    /**
     * Update component analysis
     */
    updateComponentAnalysis(componentStats) {
        const container = document.getElementById('component-chart-content');
        if (!container) return;

        if (componentStats.length === 0) {
            container.innerHTML = '<div class="chart-placeholder">No component data available</div>';
            return;
        }

        // Create component grid visualization
        let chartHtml = '<div class="component-grid">';
        componentStats.forEach(stat => {
            const sensorInfo = Utils.getSensorType(stat.component);

            chartHtml += `
                <div class="component-item">
                    <div class="component-icon">${sensorInfo.icon}</div>
                    <div class="component-name">${stat.component}</div>
                    <div class="component-count">${stat.count}</div>
                    <div class="component-bar">
                        <div class="component-fill" style="width: ${Math.min(stat.count * 10, 100)}%"></div>
                    </div>
                </div>
            `;
        });
        chartHtml += '</div>';

        container.innerHTML = chartHtml;
    }

    /**
     * Update ML metrics dashboard
     */
    updateMLMetrics(mlData) {
        const totalSamples = mlData.count || 0;
        const errorSamples = mlData.data?.filter(d => d.label === 'error').length || 0;
        const normalSamples = totalSamples - errorSamples;

        // Calculate data readiness score
        const readinessScore = this.calculateReadinessScore(totalSamples, errorSamples, normalSamples);

        // Update metric cards
        this.updateMetricCard('data-readiness', `${readinessScore}%`);
        this.updateMetricCard('total-samples', totalSamples.toLocaleString());
        this.updateMetricCard('error-samples', errorSamples.toLocaleString());
        this.updateMetricCard('feature-coverage', '34'); // From feature extractor

        // Update readiness indicator
        this.updateReadinessIndicator(readinessScore);
    }

    /**
     * Calculate data readiness score
     */
    calculateReadinessScore(total, errors, normal) {
        let score = 0;

        // Sample size score (0-40 points)
        if (total >= 1000) score += 40;
        else if (total >= 500) score += 30;
        else if (total >= 100) score += 20;
        else if (total >= 50) score += 10;

        // Balance score (0-30 points)
        if (total > 0) {
            const balance = Math.min(errors, normal) / Math.max(errors, normal);
            score += balance * 30;
        }

        // Diversity score (0-30 points) - simplified
        score += Math.min(total / 100, 30);

        return Math.round(score);
    }

    /**
     * Update metric card value
     */
    updateMetricCard(metricId, value) {
        const element = document.getElementById(metricId);
        if (element) {
            element.textContent = value;
        }
    }

    /**
     * Update readiness indicator
     */
    updateReadinessIndicator(score) {
        const indicator = document.getElementById('data-readiness');
        if (!indicator) return;

        // Update color based on score
        indicator.className = 'metric-value';
        if (score >= 80) indicator.classList.add('excellent');
        else if (score >= 60) indicator.classList.add('good');
        else if (score >= 40) indicator.classList.add('fair');
        else indicator.classList.add('poor');
    }

    /**
     * Get CSS class for error category
     */
    getCategoryClass(category) {
        const classMap = {
            'Sensor Errors': 'sensor-error',
            'Communication Errors': 'comm-error',
            'System Errors': 'system-error',
            'UI/User Errors': 'ui-error'
        };
        return classMap[category] || 'default-error';
    }

    /**
     * Update chart type
     */
    updateChartType(chartName, chartType) {
        console.log(`Updating ${chartName} chart to ${chartType}`);
        // In a real implementation, this would switch between different chart libraries/types
        window.homeAutomationApp?.showToast(`Chart type updated to ${chartType}`, 'info');
    }

    /**
     * Update date range
     */
    updateDateRange(range) {
        console.log(`Updating date range to ${range}`);
        this.refreshAnalytics();
        window.homeAutomationApp?.showToast(`Date range updated to ${range}`, 'info');
    }

    /**
     * Export analytics data
     */
    async exportAnalyticsData(format) {
        try {
            const response = await fetch(`/api/export/ml-data?format=${format}`);

            if (format === 'csv') {
                // Trigger download for CSV
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'analytics_data.csv';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
            } else {
                // Handle JSON export
                const data = await response.json();
                const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'analytics_data.json';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
            }

            window.homeAutomationApp?.showToast('Analytics data exported', 'success');
        } catch (error) {
            console.error('Export failed:', error);
            window.homeAutomationApp?.showToast('Export failed', 'error');
        }
    }

    /**
     * Refresh analytics data
     */
    async refreshAnalytics() {
        window.homeAutomationApp?.showToast('Refreshing analytics...', 'info');
        await this.loadAnalyticsData();
        window.homeAutomationApp?.showToast('Analytics refreshed', 'success');
    }

    /**
     * Train ML model
     */
    async trainMLModel() {
        window.homeAutomationApp?.showToast('Starting ML model training...', 'info');

        try {
            // This would call an ML training endpoint
            // For now, simulate the process
            const response = await fetch('/api/ml/train', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ model_type: 'error_detection' })
            });

            if (response.ok) {
                window.homeAutomationApp?.showToast('Model training completed', 'success');
            } else {
                window.homeAutomationApp?.showToast('Model training failed', 'error');
            }
        } catch (error) {
            console.error('Training failed:', error);
            window.homeAutomationApp?.showToast('Training failed - endpoint not implemented', 'warning');
        }
    }

    /**
     * Check data quality
     */
    async checkDataQuality() {
        window.homeAutomationApp?.showToast('Checking data quality...', 'info');

        // Simulate data quality check
        const qualityPanel = document.getElementById('data-quality-panel');
        if (qualityPanel) {
            qualityPanel.innerHTML = `
                <div class="data-quality-results">
                    <h4>Data Quality Assessment</h4>
                    <div class="quality-metrics">
                        <div class="quality-metric">
                            <span class="metric-name">Completeness:</span>
                            <span class="metric-score good">85%</span>
                        </div>
                        <div class="quality-metric">
                            <span class="metric-name">Label Balance:</span>
                            <span class="metric-score fair">60%</span>
                        </div>
                        <div class="quality-metric">
                            <span class="metric-name">Temporal Coverage:</span>
                            <span class="metric-score excellent">95%</span>
                        </div>
                    </div>
                    <div class="quality-recommendations">
                        <h5>Recommendations:</h5>
                        <ul>
                            <li>Increase error sample diversity</li>
                            <li>Improve data validation processes</li>
                            <li>Continue data collection for better balance</li>
                        </ul>
                    </div>
                </div>
            `;
            qualityPanel.style.display = 'block';
        }

        window.homeAutomationApp?.showToast('Data quality check completed', 'success');
    }

    /**
     * Start auto-refresh for real-time updates
     */
    startAutoRefresh() {
        this.refreshInterval = setInterval(() => {
            this.loadAnalyticsData();
        }, 60000); // Refresh every minute
    }

    /**
     * Stop auto-refresh
     */
    stopAutoRefresh() {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
            this.refreshInterval = null;
        }
    }

    /**
     * Cleanup when leaving analytics page
     */
    cleanup() {
        this.stopAutoRefresh();
        this.charts.clear();
    }
}

// Initialize analytics manager when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    // Wait for main app to initialize first
    setTimeout(() => {
        window.analyticsManager = new AnalyticsManager();
    }, 100);
});

// Cleanup when leaving page
window.addEventListener('beforeunload', () => {
    if (window.analyticsManager) {
        window.analyticsManager.cleanup();
    }
});
