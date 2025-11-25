// Network Devices JavaScript
document.addEventListener('DOMContentLoaded', function() {
    loadDevices();
    document.getElementById('addDeviceBtn').addEventListener('click', () => openModal());
    document.getElementById('searchInput').addEventListener('input', loadDevices);
    document.getElementById('typeFilter').addEventListener('change', loadDevices);
    document.getElementById('statusFilter').addEventListener('change', loadDevices);
    document.getElementById('deviceForm').addEventListener('submit', saveDevice);
    
    const modal = document.getElementById('deviceModal');
    document.querySelectorAll('.close, .close-btn').forEach(btn => {
        btn.addEventListener('click', () => modal.classList.remove('show'));
    });
});

async function loadDevices() {
    const search = document.getElementById('searchInput').value;
    const type = document.getElementById('typeFilter').value;
    const status = document.getElementById('statusFilter').value;
    const params = new URLSearchParams();
    if (search) params.append('search', search);
    if (type) params.append('device_type', type);
    if (status) params.append('status', status);
    
    try {
        const response = await fetch(`/api/network?${params}`);
        const devices = await response.json();
        const tbody = document.getElementById('networkTableBody');
        
        if (devices.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="no-data">No network devices found</td></tr>';
            return;
        }
        
        tbody.innerHTML = devices.map(device => `
            <tr>
                <td>${device.device_name}</td>
                <td>${device.device_type}</td>
                <td>${device.ip_address}</td>
                <td>${device.manufacturer || 'N/A'}</td>
                <td>${device.model || 'N/A'}</td>
                <td>${device.location || 'N/A'}</td>
                <td><span class="status-badge status-${device.status.toLowerCase()}">${device.status}</span></td>
                <td class="action-buttons">
                    <button class="btn btn-small btn-primary" onclick="editDevice(${device.id})">Edit</button>
                    <button class="btn btn-small btn-danger" onclick="deleteDevice(${device.id})">Delete</button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading devices:', error);
    }
}

function openModal() {
    document.getElementById('deviceForm').reset();
    document.getElementById('deviceId').value = '';
    document.getElementById('modalTitle').textContent = 'Add Network Device';
    document.getElementById('deviceModal').classList.add('show');
}

async function editDevice(id) {
    try {
        const response = await fetch(`/api/network/${id}`);
        const device = await response.json();
        
        document.getElementById('deviceId').value = device.id;
        document.getElementById('deviceName').value = device.device_name;
        document.getElementById('deviceType').value = device.device_type;
        document.getElementById('ipAddress').value = device.ip_address;
        document.getElementById('macAddress').value = device.mac_address || '';
        document.getElementById('manufacturer').value = device.manufacturer || '';
        document.getElementById('model').value = device.model || '';
        document.getElementById('firmwareVersion').value = device.firmware_version || '';
        document.getElementById('location').value = device.location || '';
        document.getElementById('portCount').value = device.port_count || '';
        document.getElementById('managementUrl').value = device.management_url || '';
        document.getElementById('status').value = device.status;
        document.getElementById('notes').value = device.notes || '';
        
        document.getElementById('modalTitle').textContent = 'Edit Network Device';
        document.getElementById('deviceModal').classList.add('show');
    } catch (error) {
        alert('Error loading device: ' + error.message);
    }
}

async function saveDevice(e) {
    e.preventDefault();
    
    const id = document.getElementById('deviceId').value;
    const data = {
        device_name: document.getElementById('deviceName').value,
        device_type: document.getElementById('deviceType').value,
        ip_address: document.getElementById('ipAddress').value,
        mac_address: document.getElementById('macAddress').value,
        manufacturer: document.getElementById('manufacturer').value,
        model: document.getElementById('model').value,
        firmware_version: document.getElementById('firmwareVersion').value,
        location: document.getElementById('location').value,
        port_count: parseInt(document.getElementById('portCount').value) || 0,
        management_url: document.getElementById('managementUrl').value,
        status: document.getElementById('status').value,
        notes: document.getElementById('notes').value
    };
    
    try {
        const url = id ? `/api/network/${id}` : '/api/network';
        const method = id ? 'PUT' : 'POST';
        
        const response = await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            document.getElementById('deviceModal').classList.remove('show');
            loadDevices();
        } else {
            alert('Error saving device');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

async function deleteDevice(id) {
    if (!confirm('Are you sure you want to delete this device?')) return;
    
    try {
        const response = await fetch(`/api/network/${id}`, { method: 'DELETE' });
        if (response.ok) {
            loadDevices();
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
}
