"""
Asset management operations for hardware, software, and network devices
"""

from datetime import datetime
import json
import time


class AssetManager:
    """Manager for all asset operations"""
    
    def __init__(self, database):
        self.db = database
    
    # ==================== Hardware Assets ====================
    
    def add_hardware_asset(self, data):
        """Add a new hardware asset"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO hardware_assets (
                    asset_tag, asset_type, manufacturer, model, serial_number,
                    hostname, ip_address, mac_address, location, department,
                    assigned_to, purchase_date, warranty_expiry, status, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data.get('asset_tag'),
                data.get('asset_type'),
                data.get('manufacturer'),
                data.get('model'),
                data.get('serial_number'),
                data.get('hostname'),
                data.get('ip_address'),
                data.get('mac_address'),
                data.get('location'),
                data.get('department'),
                data.get('assigned_to'),
                data.get('purchase_date'),
                data.get('warranty_expiry'),
                data.get('status', 'Active'),
                data.get('notes')
            ))
            
            asset_id = cursor.lastrowid
            
            # Add hardware specs if provided
            if data.get('specs'):
                specs = data['specs']
                cursor.execute('''
                    INSERT INTO hardware_specs (
                        asset_id, cpu_model, cpu_cores, ram_gb, storage_gb,
                        storage_type, gpu_model, os_name, os_version
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    asset_id,
                    specs.get('cpu_model'),
                    specs.get('cpu_cores'),
                    specs.get('ram_gb'),
                    specs.get('storage_gb'),
                    specs.get('storage_type'),
                    specs.get('gpu_model'),
                    specs.get('os_name'),
                    specs.get('os_version')
                ))
            
            self.db.log_action('CREATE', 'hardware_assets', asset_id, json.dumps(data))
            return asset_id
    
    def get_hardware_assets(self, filters=None):
        """Get all hardware assets with optional filters"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            query = '''
                SELECT h.*, s.cpu_model, s.cpu_cores, s.ram_gb, s.storage_gb,
                       s.storage_type, s.os_name, s.os_version
                FROM hardware_assets h
                LEFT JOIN hardware_specs s ON h.id = s.asset_id
                WHERE 1=1
            '''
            params = []
            
            if filters:
                if filters.get('asset_type'):
                    query += ' AND h.asset_type = ?'
                    params.append(filters['asset_type'])
                if filters.get('status'):
                    query += ' AND h.status = ?'
                    params.append(filters['status'])
                if filters.get('location'):
                    query += ' AND h.location = ?'
                    params.append(filters['location'])
                if filters.get('search'):
                    query += ''' AND (h.asset_tag LIKE ? OR h.hostname LIKE ? 
                                     OR h.manufacturer LIKE ? OR h.model LIKE ?)'''
                    search_term = f'%{filters["search"]}%'
                    params.extend([search_term] * 4)
            
            query += ' ORDER BY h.created_at DESC'
            
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_hardware_asset(self, asset_id):
        """Get a single hardware asset by ID"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT h.*, s.cpu_model, s.cpu_cores, s.ram_gb, s.storage_gb,
                       s.storage_type, s.gpu_model, s.os_name, s.os_version
                FROM hardware_assets h
                LEFT JOIN hardware_specs s ON h.id = s.asset_id
                WHERE h.id = ?
            ''', (asset_id,))
            
            result = cursor.fetchone()
            return dict(result) if result else None
    
    def update_hardware_asset(self, asset_id, data):
        """Update a hardware asset"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE hardware_assets
                SET asset_type=?, manufacturer=?, model=?, serial_number=?,
                    hostname=?, ip_address=?, mac_address=?, location=?,
                    department=?, assigned_to=?, purchase_date=?, warranty_expiry=?,
                    status=?, notes=?, updated_at=CURRENT_TIMESTAMP
                WHERE id=?
            ''', (
                data.get('asset_type'),
                data.get('manufacturer'),
                data.get('model'),
                data.get('serial_number'),
                data.get('hostname'),
                data.get('ip_address'),
                data.get('mac_address'),
                data.get('location'),
                data.get('department'),
                data.get('assigned_to'),
                data.get('purchase_date'),
                data.get('warranty_expiry'),
                data.get('status'),
                data.get('notes'),
                asset_id
            ))
            
            self.db.log_action('UPDATE', 'hardware_assets', asset_id, json.dumps(data))
            return cursor.rowcount > 0
    
    def delete_hardware_asset(self, asset_id):
        """Delete a hardware asset"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM hardware_assets WHERE id=?', (asset_id,))
            self.db.log_action('DELETE', 'hardware_assets', asset_id)
            return cursor.rowcount > 0
    
    # ==================== Software Assets ====================
    
    def add_software_asset(self, data):
        """Add a new software asset"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO software_assets (
                    name, version, vendor, license_key, license_type,
                    seats_total, seats_used, purchase_date, expiry_date,
                    cost, status, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data.get('name'),
                data.get('version'),
                data.get('vendor'),
                data.get('license_key'),
                data.get('license_type'),
                data.get('seats_total', 1),
                data.get('seats_used', 0),
                data.get('purchase_date'),
                data.get('expiry_date'),
                data.get('cost'),
                data.get('status', 'Active'),
                data.get('notes')
            ))
            
            software_id = cursor.lastrowid
            self.db.log_action('CREATE', 'software_assets', software_id, json.dumps(data))
            return software_id
    
    def get_software_assets(self, filters=None):
        """Get all software assets with optional filters"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            query = 'SELECT * FROM software_assets WHERE 1=1'
            params = []
            
            if filters:
                if filters.get('status'):
                    query += ' AND status = ?'
                    params.append(filters['status'])
                if filters.get('search'):
                    query += ' AND (name LIKE ? OR vendor LIKE ?)'
                    search_term = f'%{filters["search"]}%'
                    params.extend([search_term, search_term])
            
            query += ' ORDER BY created_at DESC'
            
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_software_asset(self, software_id):
        """Get a single software asset by ID"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM software_assets WHERE id=?', (software_id,))
            result = cursor.fetchone()
            return dict(result) if result else None
    
    def update_software_asset(self, software_id, data):
        """Update a software asset"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE software_assets
                SET name=?, version=?, vendor=?, license_key=?, license_type=?,
                    seats_total=?, seats_used=?, purchase_date=?, expiry_date=?,
                    cost=?, status=?, notes=?, updated_at=CURRENT_TIMESTAMP
                WHERE id=?
            ''', (
                data.get('name'),
                data.get('version'),
                data.get('vendor'),
                data.get('license_key'),
                data.get('license_type'),
                data.get('seats_total'),
                data.get('seats_used'),
                data.get('purchase_date'),
                data.get('expiry_date'),
                data.get('cost'),
                data.get('status'),
                data.get('notes'),
                software_id
            ))
            
            self.db.log_action('UPDATE', 'software_assets', software_id, json.dumps(data))
            return cursor.rowcount > 0
    
    def delete_software_asset(self, software_id):
        """Delete a software asset"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM software_assets WHERE id=?', (software_id,))
            self.db.log_action('DELETE', 'software_assets', software_id)
            return cursor.rowcount > 0
    
    # ==================== Network Devices ====================
    
    def add_network_device(self, data):
        """Add a new network device"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO network_devices (
                    device_name, device_type, ip_address, mac_address,
                    manufacturer, model, firmware_version, location,
                    port_count, management_url, status, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data.get('device_name'),
                data.get('device_type'),
                data.get('ip_address'),
                data.get('mac_address'),
                data.get('manufacturer'),
                data.get('model'),
                data.get('firmware_version'),
                data.get('location'),
                data.get('port_count'),
                data.get('management_url'),
                data.get('status', 'Active'),
                data.get('notes')
            ))
            
            device_id = cursor.lastrowid
            self.db.log_action('CREATE', 'network_devices', device_id, json.dumps(data))
            return device_id
    
    def get_network_devices(self, filters=None):
        """Get all network devices with optional filters"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            query = 'SELECT * FROM network_devices WHERE 1=1'
            params = []
            
            if filters:
                if filters.get('device_type'):
                    query += ' AND device_type = ?'
                    params.append(filters['device_type'])
                if filters.get('status'):
                    query += ' AND status = ?'
                    params.append(filters['status'])
                if filters.get('search'):
                    query += ' AND (device_name LIKE ? OR ip_address LIKE ?)'
                    search_term = f'%{filters["search"]}%'
                    params.extend([search_term, search_term])
            
            query += ' ORDER BY created_at DESC'
            
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_network_device(self, device_id):
        """Get a single network device by ID"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM network_devices WHERE id=?', (device_id,))
            result = cursor.fetchone()
            return dict(result) if result else None
    
    def update_network_device(self, device_id, data):
        """Update a network device"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE network_devices
                SET device_name=?, device_type=?, ip_address=?, mac_address=?,
                    manufacturer=?, model=?, firmware_version=?, location=?,
                    port_count=?, management_url=?, status=?, notes=?,
                    updated_at=CURRENT_TIMESTAMP
                WHERE id=?
            ''', (
                data.get('device_name'),
                data.get('device_type'),
                data.get('ip_address'),
                data.get('mac_address'),
                data.get('manufacturer'),
                data.get('model'),
                data.get('firmware_version'),
                data.get('location'),
                data.get('port_count'),
                data.get('management_url'),
                data.get('status'),
                data.get('notes'),
                device_id
            ))
            
            self.db.log_action('UPDATE', 'network_devices', device_id, json.dumps(data))
            return cursor.rowcount > 0
    
    def delete_network_device(self, device_id):
        """Delete a network device"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM network_devices WHERE id=?', (device_id,))
            self.db.log_action('DELETE', 'network_devices', device_id)
            return cursor.rowcount > 0
    
    # ==================== Maintenance History ====================
    
    def add_maintenance_record(self, data):
        """Add a maintenance record"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO maintenance_history (
                    asset_id, asset_type, maintenance_type, description,
                    performed_by, performed_date, cost, next_maintenance_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data.get('asset_id'),
                data.get('asset_type'),
                data.get('maintenance_type'),
                data.get('description'),
                data.get('performed_by'),
                data.get('performed_date'),
                data.get('cost'),
                data.get('next_maintenance_date')
            ))
            
            return cursor.lastrowid
    
    def get_maintenance_history(self, asset_id=None, asset_type=None):
        """Get maintenance history"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            query = 'SELECT * FROM maintenance_history WHERE 1=1'
            params = []
            
            if asset_id:
                query += ' AND asset_id = ?'
                params.append(asset_id)
            if asset_type:
                query += ' AND asset_type = ?'
                params.append(asset_type)
            
            query += ' ORDER BY performed_date DESC'
            
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
