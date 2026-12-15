// API endpoints
const API_DATA = '/api/data';
const API_CONFIG = '/api/config';
const API_HISTORY = '/api/history';

// Update intervals
let updateInterval;
let freshnessInterval;
let config = {};

// Initialize dashboard
document.addEventListener('DOMContentLoaded', () => {
    loadConfig();
    fetchData();
    startAutoUpdate();
    freshnessInterval = setInterval(updateReadingFreshness, 1000);
});

// Load system configuration
async function loadConfig() {
    try {
        const response = await fetch(API_CONFIG);
        config = await response.json();
        
        // Update config display
        const configGrid = document.getElementById('config-grid');
        configGrid.innerHTML = `
            <div class="config-item">
                <div class="config-label">Max Soil Moisture</div>
                <div class="config-value">${config.soil_threshold_max}%</div>
            </div>
            <div class="config-item">
                <div class="config-label">Rain Threshold</div>
                <div class="config-value">${config.rain_threshold}%</div>
            </div>
            <div class="config-item">
                <div class="config-label">High Humidity</div>
                <div class="config-value">${config.humidity_threshold}%</div>
            </div>
            <div class="config-item">
                <div class="config-label">High Temperature</div>
                <div class="config-value">${config.temp_threshold}°C</div>
            </div>
            <div class="config-item">
                <div class="config-label">Dry Soil Threshold</div>
                <div class="config-value">${config.soil_dry_threshold}%</div>
            </div>
            <div class="config-item">
                <div class="config-label">Update Interval</div>
                <div class="config-value">${config.loop_interval}s</div>
            </div>
        `;
        
        // Update simulation badge
        if (config.simulation_mode) {
            document.getElementById('simulation-badge').style.display = 'inline-flex';
        }
        
        // Update interval display
        document.getElementById('update-interval').textContent = config.loop_interval;
        startAutoUpdate();
        
    } catch (error) {
        console.error('Error loading config:', error);
    }
}

// Fetch irrigation data
async function fetchData() {
    try {
        const [response, historyResponse] = await Promise.all([
            fetch(API_DATA),
            fetch(API_HISTORY)
        ]);
        if (!response.ok || !historyResponse.ok) {
            throw new Error('Dashboard API request failed');
        }
        const data = await response.json();
        const history = await historyResponse.json();
        
        updateDashboard(data);
        updateHistoryChart(history);
        updateConnectionStatus(true);
        
    } catch (error) {
        console.error('Error fetching data:', error);
        updateConnectionStatus(false);
    }
}

function updateHistoryChart(history) {
    const canvas = document.getElementById('history-chart');
    const emptyMessage = document.getElementById('chart-empty');
    const context = canvas.getContext('2d');
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    const pixelRatio = window.devicePixelRatio || 1;

    canvas.width = width * pixelRatio;
    canvas.height = height * pixelRatio;
    context.scale(pixelRatio, pixelRatio);
    context.clearRect(0, 0, width, height);

    if (!history.length) {
        emptyMessage.style.display = 'block';
        return;
    }

    emptyMessage.style.display = 'none';
    const padding = { top: 16, right: 12, bottom: 28, left: 36 };
    const chartWidth = width - padding.left - padding.right;
    const chartHeight = height - padding.top - padding.bottom;
    const soilColor = getComputedStyle(document.documentElement)
        .getPropertyValue('--accent-green').trim();
    const rainColor = getComputedStyle(document.documentElement)
        .getPropertyValue('--accent-blue').trim();
    const gridColor = getComputedStyle(document.documentElement)
        .getPropertyValue('--border-color').trim();

    context.font = '11px Segoe UI, sans-serif';
    context.textAlign = 'right';
    context.textBaseline = 'middle';
    context.fillStyle = '#a0a8c0';

    [0, 50, 100].forEach((value) => {
        const y = padding.top + chartHeight * (1 - value / 100);
        context.beginPath();
        context.strokeStyle = gridColor;
        context.moveTo(padding.left, y);
        context.lineTo(width - padding.right, y);
        context.stroke();
        context.fillText(`${value}%`, padding.left - 7, y);
    });

    const drawLine = (key, color) => {
        context.beginPath();
        context.strokeStyle = color;
        context.lineWidth = 2;
        history.forEach((point, index) => {
            const x = padding.left + (history.length === 1
                ? chartWidth / 2
                : (index / (history.length - 1)) * chartWidth);
            const value = Math.max(0, Math.min(100, Number(point[key]) || 0));
            const y = padding.top + chartHeight * (1 - value / 100);
            if (index === 0) {
                context.moveTo(x, y);
            } else {
                context.lineTo(x, y);
            }
        });
        context.stroke();
    };

    drawLine('soil_moisture', soilColor);
    drawLine('rain_prob', rainColor);
    context.textAlign = 'left';
    context.textBaseline = 'top';
    context.fillStyle = '#a0a8c0';
    context.fillText(history[0].timestamp, padding.left, height - padding.bottom + 8);
    context.textAlign = 'right';
    context.fillText(history[history.length - 1].timestamp, width - padding.right, height - padding.bottom + 8);
}

// Update dashboard with new data
function updateDashboard(data) {
    // Update timestamp
    document.getElementById('timestamp').textContent = data.timestamp;
    
    // Update location
    document.getElementById('location').innerHTML = `
        <i class="fas fa-map-marker-alt"></i>
        <span>${data.location}</span>
    `;
    
    // Update sensor values
    updateSensor('soil-moisture', data.soil_moisture, 'soil-progress');
    updateSensor('temperature', data.temperature, 'temp-progress', 0, 50);
    updateSensor('humidity', data.humidity, 'humidity-progress');
    updateSensor('rain-forecast', data.rain_prob, 'rain-progress');
    
    // Update AI prediction
    document.getElementById('ai-prediction').textContent = data.ai_prediction.toFixed(1);
    
    // Update decision card
    updateDecisionCard(data);
    updateReadingFreshness(data);
    updateSmartAlerts(data);
}

function updateSmartAlerts(data) {
    const list = document.getElementById('alerts-list');
    const count = document.getElementById('alert-count');
    const alerts = [];

    if (data.state === 'MODEL_MISSING') {
        alerts.push({
            level: 'warning',
            icon: 'fa-triangle-exclamation',
            message: 'AI model is unavailable. Train the model to enable irrigation recommendations.'
        });
    } else if (data.state !== 'OK') {
        alerts.push({
            level: 'warning',
            icon: 'fa-triangle-exclamation',
            message: 'Current readings are unavailable. Do not rely on the previous irrigation recommendation.'
        });
    } else {
        const readingTime = Date.parse(data.updated_at || '');
        const readingAge = (Date.now() - readingTime) / 1000;
        const maxAge = Math.max(30, (Number(config.loop_interval) || 10) * 3);
        if (!Number.isFinite(readingAge) || readingAge > maxAge) {
            alerts.push({
                level: 'warning',
                icon: 'fa-clock',
                message: 'Sensor readings are missing a valid timestamp or are out of date. Check the system update process.'
            });
        } else {
            if (data.soil_moisture < Number(config.soil_dry_threshold)) {
                alerts.push({
                    level: 'warning',
                    icon: 'fa-seedling',
                    message: `Soil is dry (${Number(data.soil_moisture).toFixed(1)}%). Dry-soil threshold: ${config.soil_dry_threshold}%.`
                });
            }
            if (data.rain_prob > Number(config.rain_threshold)) {
                alerts.push({
                    level: 'info',
                    icon: 'fa-cloud-rain',
                    message: `Rain is likely (${Number(data.rain_prob).toFixed(1)}%). The system may skip watering above ${config.rain_threshold}%.`
                });
            }
            if (data.temperature > Number(config.temp_threshold)) {
                alerts.push({
                    level: 'warning',
                    icon: 'fa-temperature-high',
                    message: `High temperature detected (${Number(data.temperature).toFixed(1)}°C), above the ${config.temp_threshold}°C threshold.`
                });
            }
            if (data.soil_moisture > Number(config.soil_threshold_max)) {
                alerts.push({
                    level: 'info',
                    icon: 'fa-droplet',
                    message: `Soil moisture is high (${Number(data.soil_moisture).toFixed(1)}%). Irrigation is skipped above ${config.soil_threshold_max}%.`
                });
            }
        }
    }

    count.textContent = alerts.length;
    count.classList.toggle('has-alerts', alerts.length > 0);
    list.replaceChildren();

    if (!alerts.length) {
        const item = document.createElement('li');
        item.className = 'alert-item alert-ok';
        const icon = document.createElement('i');
        icon.className = 'fas fa-circle-check';
        icon.setAttribute('aria-hidden', 'true');
        const message = document.createElement('span');
        message.textContent = 'No active alerts. Conditions are within configured limits.';
        item.append(icon, message);
        list.append(item);
        return;
    }

    alerts.forEach((alert) => {
        const item = document.createElement('li');
        item.className = `alert-item alert-${alert.level}`;
        const icon = document.createElement('i');
        icon.className = `fas ${alert.icon}`;
        icon.setAttribute('aria-hidden', 'true');
        const message = document.createElement('span');
        message.textContent = alert.message;
        item.append(icon, message);
        list.append(item);
    });
}

function updateReadingFreshness(data = null) {
    const status = document.getElementById('reading-status');
    const label = document.getElementById('reading-freshness');
    const timestamp = data?.updated_at || status.dataset.updatedAt;
    const state = data?.state || status.dataset.state || 'LOADING';

    if (data) {
        status.dataset.updatedAt = data.updated_at || '';
        status.dataset.state = state;
    }

    status.classList.remove('fresh', 'stale', 'error');
    if (state === 'MODEL_MISSING') {
        label.textContent = 'Model not found';
        status.classList.add('error');
        return;
    }
    if (!timestamp) {
        label.textContent = state === 'ERROR' ? 'Reading update failed' : 'Waiting for readings...';
        status.classList.add(state === 'ERROR' ? 'error' : 'stale');
        return;
    }

    const ageSeconds = Math.max(0, Math.floor((Date.now() - Date.parse(timestamp)) / 1000));
    const maxAge = Math.max(30, (Number(config.loop_interval) || 10) * 3);
    const ageLabel = ageSeconds < 2 ? 'just now' : `${ageSeconds}s ago`;
    if (state === 'ERROR') {
        label.textContent = `Update failed · last reading ${ageLabel}`;
        status.classList.add('error');
    } else if (ageSeconds > maxAge) {
        label.textContent = `Stale reading · ${ageLabel}`;
        status.classList.add('stale');
    } else {
        label.textContent = `Live · updated ${ageLabel}`;
        status.classList.add('fresh');
    }
}

// Update individual sensor
function updateSensor(elementId, value, progressId, min = 0, max = 100) {
    const displayValue = typeof value === 'number' ? value.toFixed(1) : value;
    document.getElementById(elementId).textContent = displayValue;
    
    // Update progress bar
    const percentage = ((value - min) / (max - min)) * 100;
    document.getElementById(progressId).style.width = `${Math.min(100, Math.max(0, percentage))}%`;
}

// Update decision card
function updateDecisionCard(data) {
    const card = document.getElementById('decision-card');
    const icon = document.getElementById('decision-icon');
    const status = document.getElementById('decision-status');
    const reason = document.getElementById('decision-reason');
    const durationDisplay = document.getElementById('duration-display');
    const duration = document.getElementById('pump-duration');
    
    // Remove existing classes
    card.classList.remove('irrigate', 'skip', 'warning');
    icon.classList.remove('irrigate', 'skip', 'warning');

    if (data.state !== 'OK') {
        card.classList.add('warning');
        icon.classList.add('warning');
        icon.innerHTML = '<i class="fas fa-triangle-exclamation"></i>';
        status.textContent = data.state === 'MODEL_MISSING' ? 'MODEL UNAVAILABLE' : 'READING UNAVAILABLE';
        reason.textContent = data.reason;
        durationDisplay.style.display = 'none';
        return;
    }
    
    if (data.decision === 'IRRIGATE') {
        // Irrigate mode
        card.classList.add('irrigate');
        icon.classList.add('irrigate');
        icon.innerHTML = '<i class="fas fa-tint"></i>';
        status.textContent = 'IRRIGATING';
        reason.textContent = data.reason;
        duration.textContent = data.final_duration;
        durationDisplay.style.display = 'flex';
        
    } else if (data.decision === 'SKIP') {
        // Skip mode
        card.classList.add('skip');
        icon.classList.add('skip');
        icon.innerHTML = '<i class="fas fa-ban"></i>';
        status.textContent = 'SKIPPED';
        reason.textContent = data.reason;
        durationDisplay.style.display = 'none';
        
    } else {
        // Loading/Error state
        icon.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
        status.textContent = data.decision;
        reason.textContent = data.reason;
        durationDisplay.style.display = 'none';
    }
}

// Update connection status
function updateConnectionStatus(connected) {
    const statusElement = document.getElementById('connection-status');
    
    if (connected) {
        statusElement.textContent = 'Connected';
        statusElement.style.color = 'var(--accent-green)';
    } else {
        statusElement.textContent = 'Disconnected';
        statusElement.style.color = 'var(--accent-red)';
    }
}

// Start auto-update
function startAutoUpdate() {
    // Clear existing interval
    if (updateInterval) {
        clearInterval(updateInterval);
    }
    
    // Keep requests aligned with the sensor sampling interval.
    updateInterval = setInterval(fetchData, Math.max(2000, (Number(config.loop_interval) || 10) * 1000));
}

// Stop auto-update (for cleanup)
function stopAutoUpdate() {
    if (updateInterval) {
        clearInterval(updateInterval);
    }
}

// Handle page visibility (pause updates when tab is hidden)
document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
        stopAutoUpdate();
    } else {
        startAutoUpdate();
        fetchData(); // Immediate update when tab becomes visible
    }
});

window.addEventListener('resize', () => {
    fetch(API_HISTORY)
        .then((response) => response.json())
        .then(updateHistoryChart)
        .catch((error) => console.error('Error resizing history chart:', error));
});
