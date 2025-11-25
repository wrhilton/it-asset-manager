// Software Assets JavaScript - Similar structure to hardware.js
document.addEventListener('DOMContentLoaded', function() {
    loadSoftware();
    document.getElementById('addSoftwareBtn').addEventListener('click', () => openModal());
    document.getElementById('searchInput').addEventListener('input', loadSoftware);
    document.getElementById('statusFilter').addEventListener('change', loadSoftware);
    document.getElementById('softwareForm').addEventListener('submit', saveSoftware);
    
    const modal = document.getElementById('softwareModal');
    document.querySelectorAll('.close, .close-btn').forEach(btn => {
        btn.addEventListener('click', () => modal.classList.remove('show'));
    });
});

async function loadSoftware() {
    const search = document.getElementById('searchInput').value;
    const status = document.getElementById('statusFilter').value;
    const params = new URLSearchParams();
    if (search) params.append('search', search);
    if (status) params.append('status', status);
    
    try {
        const response = await fetch(`/api/software?${params}`);
        const software = await response.json();
        const tbody = document.getElementById('softwareTableBody');
        
        if (software.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="no-data">No software licenses found</td></tr>';
            return;
        }
        
        tbody.innerHTML = software.map(sw => `
            <tr>
                <td>${sw.name}</td>
                <td>${sw.version || 'N/A'}</td>
                <td>${sw.vendor || 'N/A'}</td>
                <td>${sw.license_type || 'N/A'}</td>
                <td>${sw.seats_used}/${sw.seats_total}</td>
                <td>${sw.expiry_date || 'N/A'}</td>
                <td><span class="status-badge status-${sw.status.toLowerCase()}">${sw.status}</span></td>
                <td class="action-buttons">
                    <button class="btn btn-small btn-primary" onclick="editSoftware(${sw.id})">Edit</button>
                    <button class="btn btn-small btn-danger" onclick="deleteSoftware(${sw.id})">Delete</button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading software:', error);
    }
}

function openModal() {
    document.getElementById('softwareForm').reset();
    document.getElementById('softwareId').value = '';
    document.getElementById('modalTitle').textContent = 'Add Software License';
    document.getElementById('softwareModal').classList.add('show');
}

async function editSoftware(id) {
    try {
        const response = await fetch(`/api/software/${id}`);
        const sw = await response.json();
        
        document.getElementById('softwareId').value = sw.id;
        document.getElementById('name').value = sw.name;
        document.getElementById('version').value = sw.version || '';
        document.getElementById('vendor').value = sw.vendor || '';
        document.getElementById('licenseType').value = sw.license_type || '';
        document.getElementById('seatsTotal').value = sw.seats_total;
        document.getElementById('seatsUsed').value = sw.seats_used;
        document.getElementById('purchaseDate').value = sw.purchase_date || '';
        document.getElementById('expiryDate').value = sw.expiry_date || '';
        document.getElementById('cost').value = sw.cost || '';
        document.getElementById('status').value = sw.status;
        document.getElementById('licenseKey').value = sw.license_key || '';
        document.getElementById('notes').value = sw.notes || '';
        
        document.getElementById('modalTitle').textContent = 'Edit Software License';
        document.getElementById('softwareModal').classList.add('show');
    } catch (error) {
        alert('Error loading software: ' + error.message);
    }
}

async function saveSoftware(e) {
    e.preventDefault();
    
    const id = document.getElementById('softwareId').value;
    const data = {
        name: document.getElementById('name').value,
        version: document.getElementById('version').value,
        vendor: document.getElementById('vendor').value,
        license_type: document.getElementById('licenseType').value,
        seats_total: parseInt(document.getElementById('seatsTotal').value),
        seats_used: parseInt(document.getElementById('seatsUsed').value),
        purchase_date: document.getElementById('purchaseDate').value,
        expiry_date: document.getElementById('expiryDate').value,
        cost: parseFloat(document.getElementById('cost').value) || 0,
        status: document.getElementById('status').value,
        license_key: document.getElementById('licenseKey').value,
        notes: document.getElementById('notes').value
    };
    
    try {
        const url = id ? `/api/software/${id}` : '/api/software';
        const method = id ? 'PUT' : 'POST';
        
        const response = await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            document.getElementById('softwareModal').classList.remove('show');
            loadSoftware();
        } else {
            alert('Error saving software');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

async function deleteSoftware(id) {
    if (!confirm('Are you sure you want to delete this software license?')) return;
    
    try {
        const response = await fetch(`/api/software/${id}`, { method: 'DELETE' });
        if (response.ok) {
            loadSoftware();
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
}
