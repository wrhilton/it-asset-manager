// Hardware Assets JavaScript

document.addEventListener('DOMContentLoaded', function() {
    loadHardware();
    
    document.getElementById('addAssetBtn').addEventListener('click', () => openModal());
    document.getElementById('exportBtn').addEventListener('click', () => window.location.href = '/api/export/hardware/csv');
    document.getElementById('searchInput').addEventListener('input', loadHardware);
    document.getElementById('typeFilter').addEventListener('change', loadHardware);
    document.getElementById('statusFilter').addEventListener('change', loadHardware);
    document.getElementById('assetForm').addEventListener('submit', saveAsset);
    
    const modal = document.getElementById('assetModal');
    document.querySelectorAll('.close, .close-btn').forEach(btn => {
        btn.addEventListener('click', () => modal.classList.remove('show'));
    });
    window.addEventListener('click', (e) => {
        if (e.target === modal) modal.classList.remove('show');
    });
});

async function loadHardware() {
    const search = document.getElementById('searchInput').value;
    const type = document.getElementById('typeFilter').value;
    const status = document.getElementById('statusFilter').value;
    
    const params = new URLSearchParams();
    if (search) params.append('search', search);
    if (type) params.append('asset_type', type);
    if (status) params.append('status', status);
    
    try {
        const response = await fetch(`/api/hardware?${params}`);
        const assets = await response.json();
        const tbody = document.getElementById('hardwareTableBody');
        
        if (assets.length === 0) {
            tbody.innerHTML = '<tr><td colspan="9" class="no-data">No hardware assets found</td></tr>';
            return;
        }
        
        tbody.innerHTML = assets.map(asset => `
            <tr>
                <td>${asset.asset_tag}</td>
                <td>${asset.asset_type}</td>
                <td>${asset.manufacturer || 'N/A'}</td>
                <td>${asset.model || 'N/A'}</td>
                <td>${asset.hostname || 'N/A'}</td>
                <td>${asset.location || 'N/A'}</td>
                <td>${asset.assigned_to || 'N/A'}</td>
                <td><span class="status-badge status-${asset.status.toLowerCase()}">${asset.status}</span></td>
                <td class="action-buttons">
                    <button class="btn btn-small btn-primary" onclick="editAsset(${asset.id})">Edit</button>
                    <button class="btn btn-small btn-danger" onclick="deleteAsset(${asset.id})">Delete</button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading hardware:', error);
    }
}

function openModal(assetId = null) {
    const modal = document.getElementById('assetModal');
    const form = document.getElementById('assetForm');
    
    form.reset();
    document.getElementById('assetId').value = '';
    document.getElementById('modalTitle').textContent = 'Add Hardware Asset';
    
    modal.classList.add('show');
}

async function editAsset(id) {
    try {
        const response = await fetch(`/api/hardware/${id}`);
        const asset = await response.json();
        
        document.getElementById('assetId').value = asset.id;
        document.getElementById('assetTag').value = asset.asset_tag;
        document.getElementById('assetType').value = asset.asset_type;
        document.getElementById('manufacturer').value = asset.manufacturer || '';
        document.getElementById('model').value = asset.model || '';
        document.getElementById('serialNumber').value = asset.serial_number || '';
        document.getElementById('hostname').value = asset.hostname || '';
        document.getElementById('ipAddress').value = asset.ip_address || '';
        document.getElementById('macAddress').value = asset.mac_address || '';
        document.getElementById('location').value = asset.location || '';
        document.getElementById('department').value = asset.department || '';
        document.getElementById('assignedTo').value = asset.assigned_to || '';
        document.getElementById('purchaseDate').value = asset.purchase_date || '';
        document.getElementById('warrantyExpiry').value = asset.warranty_expiry || '';
        document.getElementById('status').value = asset.status;
        document.getElementById('notes').value = asset.notes || '';
        
        document.getElementById('modalTitle').textContent = 'Edit Hardware Asset';
        document.getElementById('assetModal').classList.add('show');
    } catch (error) {
        alert('Error loading asset: ' + error.message);
    }
}

async function saveAsset(e) {
    e.preventDefault();
    
    const id = document.getElementById('assetId').value;
    const data = {
        asset_tag: document.getElementById('assetTag').value,
        asset_type: document.getElementById('assetType').value,
        manufacturer: document.getElementById('manufacturer').value,
        model: document.getElementById('model').value,
        serial_number: document.getElementById('serialNumber').value,
        hostname: document.getElementById('hostname').value,
        ip_address: document.getElementById('ipAddress').value,
        mac_address: document.getElementById('macAddress').value,
        location: document.getElementById('location').value,
        department: document.getElementById('department').value,
        assigned_to: document.getElementById('assignedTo').value,
        purchase_date: document.getElementById('purchaseDate').value,
        warranty_expiry: document.getElementById('warrantyExpiry').value,
        status: document.getElementById('status').value,
        notes: document.getElementById('notes').value
    };
    
    try {
        const url = id ? `/api/hardware/${id}` : '/api/hardware';
        const method = id ? 'PUT' : 'POST';
        
        const response = await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            document.getElementById('assetModal').classList.remove('show');
            loadHardware();
        } else {
            alert('Error saving asset');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

async function deleteAsset(id) {
    if (!confirm('Are you sure you want to delete this asset?')) return;
    
    try {
        const response = await fetch(`/api/hardware/${id}`, { method: 'DELETE' });
        if (response.ok) {
            loadHardware();
        } else {
            alert('Error deleting asset');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
}
