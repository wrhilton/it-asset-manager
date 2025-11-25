"""
Flask Web Application for IT Asset Management System
Provides REST API and web interface
"""

from flask import Flask, render_template, jsonify, request, send_file
from flask_cors import CORS
import sys
import os
from datetime import datetime
import csv
import io

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from database import get_database
from asset_manager import AssetManager
from system_scanner import SystemScanner

app = Flask(__name__)
CORS(app)

# Initialize database and asset manager
db = get_database()
asset_mgr = AssetManager(db)


# ==================== Web Pages ====================

@app.route('/')
def index():
    """Dashboard home page"""
    return render_template('index.html')


@app.route('/hardware')
def hardware_page():
    """Hardware assets page"""
    return render_template('hardware.html')


@app.route('/software')
def software_page():
    """Software assets page"""
    return render_template('software.html')


@app.route('/network')
def network_page():
    """Network devices page"""
    return render_template('network.html')


# ==================== Statistics API ====================

@app.route('/api/statistics')
def get_statistics():
    """Get dashboard statistics"""
    try:
        stats = db.get_statistics()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== Hardware Assets API ====================

@app.route('/api/hardware', methods=['GET'])
def get_hardware():
    """Get all hardware assets"""
    try:
        filters = {
            'asset_type': request.args.get('asset_type'),
            'status': request.args.get('status'),
            'location': request.args.get('location'),
            'search': request.args.get('search')
        }
        assets = asset_mgr.get_hardware_assets(filters)
        return jsonify(assets)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/hardware/<int:asset_id>', methods=['GET'])
def get_hardware_detail(asset_id):
    """Get single hardware asset"""
    try:
        asset = asset_mgr.get_hardware_asset(asset_id)
        if asset:
            return jsonify(asset)
        return jsonify({'error': 'Asset not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/hardware', methods=['POST'])
def create_hardware():
    """Create new hardware asset"""
    try:
        data = request.json
        asset_id = asset_mgr.add_hardware_asset(data)
        return jsonify({'id': asset_id, 'message': 'Hardware asset created'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/hardware/<int:asset_id>', methods=['PUT'])
def update_hardware(asset_id):
    """Update hardware asset"""
    try:
        data = request.json
        success = asset_mgr.update_hardware_asset(asset_id, data)
        if success:
            return jsonify({'message': 'Hardware asset updated'})
        return jsonify({'error': 'Asset not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/hardware/<int:asset_id>', methods=['DELETE'])
def delete_hardware(asset_id):
    """Delete hardware asset"""
    try:
        success = asset_mgr.delete_hardware_asset(asset_id)
        if success:
            return jsonify({'message': 'Hardware asset deleted'})
        return jsonify({'error': 'Asset not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== Software Assets API ====================

@app.route('/api/software', methods=['GET'])
def get_software():
    """Get all software assets"""
    try:
        filters = {
            'status': request.args.get('status'),
            'search': request.args.get('search')
        }
        assets = asset_mgr.get_software_assets(filters)
        return jsonify(assets)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/software/<int:software_id>', methods=['GET'])
def get_software_detail(software_id):
    """Get single software asset"""
    try:
        asset = asset_mgr.get_software_asset(software_id)
        if asset:
            return jsonify(asset)
        return jsonify({'error': 'Software not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/software', methods=['POST'])
def create_software():
    """Create new software asset"""
    try:
        data = request.json
        software_id = asset_mgr.add_software_asset(data)
        return jsonify({'id': software_id, 'message': 'Software asset created'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/software/<int:software_id>', methods=['PUT'])
def update_software(software_id):
    """Update software asset"""
    try:
        data = request.json
        success = asset_mgr.update_software_asset(software_id, data)
        if success:
            return jsonify({'message': 'Software asset updated'})
        return jsonify({'error': 'Software not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/software/<int:software_id>', methods=['DELETE'])
def delete_software(software_id):
    """Delete software asset"""
    try:
        success = asset_mgr.delete_software_asset(software_id)
        if success:
            return jsonify({'message': 'Software asset deleted'})
        return jsonify({'error': 'Software not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== Network Devices API ====================

@app.route('/api/network', methods=['GET'])
def get_network():
    """Get all network devices"""
    try:
        filters = {
            'device_type': request.args.get('device_type'),
            'status': request.args.get('status'),
            'search': request.args.get('search')
        }
        devices = asset_mgr.get_network_devices(filters)
        return jsonify(devices)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/network/<int:device_id>', methods=['GET'])
def get_network_detail(device_id):
    """Get single network device"""
    try:
        device = asset_mgr.get_network_device(device_id)
        if device:
            return jsonify(device)
        return jsonify({'error': 'Device not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/network', methods=['POST'])
def create_network():
    """Create new network device"""
    try:
        data = request.json
        device_id = asset_mgr.add_network_device(data)
        return jsonify({'id': device_id, 'message': 'Network device created'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/network/<int:device_id>', methods=['PUT'])
def update_network(device_id):
    """Update network device"""
    try:
        data = request.json
        success = asset_mgr.update_network_device(device_id, data)
        if success:
            return jsonify({'message': 'Network device updated'})
        return jsonify({'error': 'Device not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/network/<int:device_id>', methods=['DELETE'])
def delete_network(device_id):
    """Delete network device"""
    try:
        success = asset_mgr.delete_network_device(device_id)
        if success:
            return jsonify({'message': 'Network device deleted'})
        return jsonify({'error': 'Device not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== System Scanner API ====================

@app.route('/api/scan/system', methods=['POST'])
def scan_system():
    """Scan current system"""
    try:
        scanner = SystemScanner()
        system_info = scanner.scan_current_system()
        return jsonify(system_info)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/scan/import', methods=['POST'])
def import_scanned_system():
    """Import scanned system as new asset"""
    try:
        scanner = SystemScanner()
        system_info = scanner.scan_current_system()
        
        # Check for errors in scan
        if 'error' in system_info.get('hardware', {}):
            return jsonify({'error': 'Failed to scan system hardware'}), 500
        
        # Create hardware asset
        hardware_data = {
            **system_info['hardware'],
            'specs': system_info['specs'],
            'purchase_date': datetime.now().date().isoformat()
        }
        
        # Get primary IP (filter out localhost)
        if system_info.get('network'):
            for net in system_info['network']:
                ip = net.get('ip_address', '')
                if ip and not ip.startswith('127.'):
                    hardware_data['ip_address'] = ip
                    break
        
        print(f"Importing system with data: {hardware_data}")  # Debug log
        
        asset_id = asset_mgr.add_hardware_asset(hardware_data)
        
        print(f"System imported with ID: {asset_id}")  # Debug log
        
        return jsonify({
            'id': asset_id,
            'message': 'System imported successfully',
            'asset_tag': hardware_data.get('asset_tag'),
            'details': system_info
        }), 201
    except Exception as e:
        import traceback
        print(f"Error importing system: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e), 'details': traceback.format_exc()}), 500


# ==================== Export API ====================

@app.route('/api/export/hardware/csv')
def export_hardware_csv():
    """Export hardware assets to CSV"""
    try:
        assets = asset_mgr.get_hardware_assets()
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            'Asset Tag', 'Type', 'Manufacturer', 'Model', 'Serial Number',
            'Hostname', 'IP Address', 'Location', 'Department', 'Assigned To',
            'Status', 'Purchase Date', 'Warranty Expiry'
        ])
        
        # Data
        for asset in assets:
            writer.writerow([
                asset.get('asset_tag', ''),
                asset.get('asset_type', ''),
                asset.get('manufacturer', ''),
                asset.get('model', ''),
                asset.get('serial_number', ''),
                asset.get('hostname', ''),
                asset.get('ip_address', ''),
                asset.get('location', ''),
                asset.get('department', ''),
                asset.get('assigned_to', ''),
                asset.get('status', ''),
                asset.get('purchase_date', ''),
                asset.get('warranty_expiry', '')
            ])
        
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'hardware_assets_{datetime.now().strftime("%Y%m%d")}.csv'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("=" * 60)
    print("IT Asset Management System")
    print("=" * 60)
    print("\nStarting web server on http://localhost:5000")
    print("\nFeatures:")
    print("  - Hardware Asset Management")
    print("  - Software License Tracking")
    print("  - Network Device Inventory")
    print("  - Automatic System Scanning")
    print("  - Export to CSV")
    print("\nPress Ctrl+C to stop")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
