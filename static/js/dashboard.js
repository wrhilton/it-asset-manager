// Dashboard JavaScript

let hardwareChart = null;
let statusChart = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    initializeCharts();
    loadStatistics();
    loadRecentHardware();
    
    // Event listeners
    document.getElementById('scanBtn').addEventListener('click', scanSystem);
    document.getElementById('exportBtn').addEventListener('click', exportData);
    
    // Modal handlers
    const modal = document.getElementById('scanModal');
    const closeButtons = document.querySelectorAll('.close, .close-btn');
    
    closeButtons.forEach(btn => {
        btn.addEventListener('click', () => modal.classList.remove('show'));
    });
    
    window.addEventListener('click', (e) => {
        if (e.target === modal) modal.classList.remove('show');
    });
    
    document.getElementById('importBtn').addEventListener('click', importSystem);
});

// Initialize charts
function initializeCharts() {
    const hardwareCtx = document.getElementById('hardwareChart').getContext('2d');
    hardwareChart = new Chart(hardwareCtx, {
        type: 'doughnut',
        data: {
            labels: [],
            datasets: [{
                data: [],
                backgroundColor: ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6']
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });

    const statusCtx = document.getElementById('statusChart').getContext('2d');
    statusChart = new Chart(statusCtx, {
        type: 'bar',
        data: {
            labels: ['Hardware', 'Software', 'Network'],
            datasets: [{
                label: 'Active',
                data: [0, 0, 0],
                backgroundColor: '#10b981'
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: { beginAtZero: true }
            }
        }
    });
}

// Load statistics
async function loadStatistics() {
    try {
        const response = await fetch('/api/statistics');
        const stats = await response.json();
        
        document.getElementById('totalHardware').textContent = stats.total_hardware;
        document.getElementById('activeHardware').textContent = `${stats.active_hardware} Active`;
        document.getElementById('totalSoftware').textContent = stats.total_software;
        document.getElementById('licenseUsage').textContent = `${stats.used_licenses}/${stats.total_licenses} Used`;
        document.getElementById('totalNetwork').textContent = stats.total_network_devices;
        document.getElementById('activeNetwork').textContent = `${stats.active_network_devices} Active`;
        document.getElementById('expiring').textContent = stats.warranties_expiring + stats.licenses_expiring;
        
        // Update charts
        if (stats.hardware_by_type && stats.hardware_by_type.length > 0) {
            hardwareChart.data.labels = stats.hardware_by_type.map(item => item.asset_type);
            hardwareChart.data.datasets[0].data = stats.hardware_by_type.map(item => item.count);
            hardwareChart.update();
        }
        
        statusChart.data.datasets[0].data = [stats.active_hardware, stats.total_software, stats.active_network_devices];
        statusChart.update();
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

// Load recent hardware
async function loadRecentHardware() {
    try {
        const response = await fetch('/api/hardware');
        const assets = await response.json();
        const tbody = document.getElementById('recentHardwareBody');
        
        if (assets.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="no-data">No assets found. Add your first asset or scan this system.</td></tr>';
            return;
        }
        
        tbody.innerHTML = assets.slice(0, 5).map(asset => `
            <tr>
                <td>${asset.asset_tag}</td>
                <td>${asset.asset_type}</td>
                <td>${asset.manufacturer || 'N/A'}</td>
                <td>${asset.model || 'N/A'}</td>
                <td>${asset.location || 'N/A'}</td>
                <td><span class="status-badge status-${asset.status.toLowerCase()}">${asset.status}</span></td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading recent hardware:', error);
    }
}

// Scan system
async function scanSystem() {
    const modal = document.getElementById('scanModal');
    const resultsDiv = document.getElementById('scanResults');
    const importBtn = document.getElementById('importBtn');
    
    modal.classList.add('show');
    resultsDiv.innerHTML = '<div class="loading">Scanning system...</div>';
    importBtn.style.display = 'none';
    
    try {
        const response = await fetch('/api/scan/system', { method: 'POST' });
        const data = await response.json();
        
        resultsDiv.innerHTML = `
            <h3>System Information</h3>
            <p><strong>Hostname:</strong> ${data.hardware.hostname}</p>
            <p><strong>Asset Tag:</strong> ${data.hardware.asset_tag}</p>
            <p><strong>Type:</strong> ${data.hardware.asset_type}</p>
            <p><strong>Manufacturer:</strong> ${data.hardware.manufacturer}</p>
            <p><strong>CPU:</strong> ${data.specs.cpu_model} (${data.specs.cpu_cores} cores)</p>
            <p><strong>RAM:</strong> ${data.specs.ram_gb} GB</p>
            <p><strong>Storage:</strong> ${data.specs.storage_gb} GB ${data.specs.storage_type}</p>
            <p><strong>OS:</strong> ${data.specs.os_name} ${data.specs.os_version}</p>
        `;
        
        importBtn.style.display = 'block';
    } catch (error) {
        resultsDiv.innerHTML = `<p class="no-data">Error scanning system: ${error.message}</p>`;
    }
}

// Import system
async function importSystem() {
    const importBtn = document.getElementById('importBtn');
    const originalText = importBtn.textContent;
    
    try {
        importBtn.disabled = true;
        importBtn.textContent = 'Importing...';
        
        const response = await fetch('/api/scan/import', { method: 'POST' });
        const result = await response.json();
        
        console.log('Import result:', result);
        
        if (response.ok && result.id) {
            alert('System imported successfully! Asset ID: ' + result.id);
            document.getElementById('scanModal').classList.remove('show');
            loadStatistics();
            loadRecentHardware();
        } else {
            alert('Error importing system: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Import error:', error);
        alert('Error importing system: ' + error.message);
    } finally {
        importBtn.disabled = false;
        importBtn.textContent = originalText;
    }
}

// Export data
function exportData() {
    window.location.href = '/api/export/hardware/csv';
}
