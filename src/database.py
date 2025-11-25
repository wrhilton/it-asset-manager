"""
Database models and initialization for IT Asset Management System
"""

import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager
import threading


class Database:
    """Database handler for IT Asset Management"""
    
    def __init__(self, db_path='data/assets.db'):
        self.db_path = db_path
        self.ensure_directory()
        self._local = threading.local()
        self.initialize_database()
    
    def ensure_directory(self):
        """Ensure the data directory exists"""
        directory = os.path.dirname(self.db_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
    
    def _get_connection(self):
        """Get a thread-local connection"""
        if not hasattr(self._local, 'conn') or self._local.conn is None:
            self._local.conn = sqlite3.connect(
                self.db_path,
                timeout=30.0,
                isolation_level=None,  # Autocommit mode
                check_same_thread=False
            )
            self._local.conn.row_factory = sqlite3.Row
            # Performance optimizations
            self._local.conn.execute('PRAGMA journal_mode=WAL')
            self._local.conn.execute('PRAGMA busy_timeout=30000')
            self._local.conn.execute('PRAGMA synchronous=NORMAL')
        return self._local.conn
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(
            self.db_path,
            timeout=30.0,
            isolation_level='DEFERRED',
            check_same_thread=False
        )
        conn.row_factory = sqlite3.Row
        conn.execute('PRAGMA journal_mode=WAL')
        conn.execute('PRAGMA busy_timeout=30000')
        
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def initialize_database(self):
        """Create all necessary tables"""
        # Use a fresh connection just for initialization
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.execute('PRAGMA journal_mode=WAL')
        cursor = conn.cursor()
        
        try:
            # Hardware Assets Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS hardware_assets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asset_tag VARCHAR(50) UNIQUE NOT NULL,
                    asset_type VARCHAR(50) NOT NULL,
                    manufacturer VARCHAR(100),
                    model VARCHAR(100),
                    serial_number VARCHAR(100),
                    hostname VARCHAR(100),
                    ip_address VARCHAR(45),
                    mac_address VARCHAR(17),
                    location VARCHAR(200),
                    department VARCHAR(100),
                    assigned_to VARCHAR(100),
                    purchase_date DATE,
                    warranty_expiry DATE,
                    status VARCHAR(50) DEFAULT 'Active',
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Hardware Specifications Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS hardware_specs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asset_id INTEGER NOT NULL,
                    cpu_model VARCHAR(200),
                    cpu_cores INTEGER,
                    ram_gb INTEGER,
                    storage_gb INTEGER,
                    storage_type VARCHAR(50),
                    gpu_model VARCHAR(200),
                    os_name VARCHAR(100),
                    os_version VARCHAR(50),
                    FOREIGN KEY (asset_id) REFERENCES hardware_assets(id) ON DELETE CASCADE
                )
            ''')
            
            # Software Assets Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS software_assets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name VARCHAR(200) NOT NULL,
                    version VARCHAR(50),
                    vendor VARCHAR(100),
                    license_key VARCHAR(200),
                    license_type VARCHAR(50),
                    seats_total INTEGER,
                    seats_used INTEGER DEFAULT 0,
                    purchase_date DATE,
                    expiry_date DATE,
                    cost DECIMAL(10,2),
                    status VARCHAR(50) DEFAULT 'Active',
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Software Installations Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS software_installations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    software_id INTEGER NOT NULL,
                    asset_id INTEGER NOT NULL,
                    installed_date DATE,
                    installed_by VARCHAR(100),
                    FOREIGN KEY (software_id) REFERENCES software_assets(id) ON DELETE CASCADE,
                    FOREIGN KEY (asset_id) REFERENCES hardware_assets(id) ON DELETE CASCADE
                )
            ''')
            
            # Network Devices Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS network_devices (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    device_name VARCHAR(100) NOT NULL,
                    device_type VARCHAR(50) NOT NULL,
                    ip_address VARCHAR(45) NOT NULL,
                    mac_address VARCHAR(17),
                    manufacturer VARCHAR(100),
                    model VARCHAR(100),
                    firmware_version VARCHAR(50),
                    location VARCHAR(200),
                    port_count INTEGER,
                    management_url VARCHAR(200),
                    status VARCHAR(50) DEFAULT 'Active',
                    last_seen TIMESTAMP,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Maintenance History Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS maintenance_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asset_id INTEGER NOT NULL,
                    asset_type VARCHAR(50) NOT NULL,
                    maintenance_type VARCHAR(50) NOT NULL,
                    description TEXT,
                    performed_by VARCHAR(100),
                    performed_date DATE NOT NULL,
                    cost DECIMAL(10,2),
                    next_maintenance_date DATE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (asset_id) REFERENCES hardware_assets(id) ON DELETE CASCADE
                )
            ''')
            
            # Audit Log Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action VARCHAR(50) NOT NULL,
                    table_name VARCHAR(50) NOT NULL,
                    record_id INTEGER,
                    changes TEXT,
                    performed_by VARCHAR(100),
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_hardware_status ON hardware_assets(status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_hardware_type ON hardware_assets(asset_type)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_software_status ON software_assets(status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_network_status ON network_devices(status)')
            
            conn.commit()
        finally:
            conn.close()
    
    def log_action(self, action, table_name, record_id=None, changes=None, performed_by='System'):
        """Log actions to audit log"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO audit_log (action, table_name, record_id, changes, performed_by)
                    VALUES (?, ?, ?, ?, ?)
                ''', (action, table_name, record_id, changes, performed_by))
        except Exception as e:
            print(f"Warning: Failed to log action: {e}")
    
    def get_statistics(self):
        """Get overall statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            stats = {}
            
            # Hardware statistics
            cursor.execute('SELECT COUNT(*) as total FROM hardware_assets')
            stats['total_hardware'] = cursor.fetchone()['total']
            
            cursor.execute("SELECT COUNT(*) as active FROM hardware_assets WHERE status='Active'")
            stats['active_hardware'] = cursor.fetchone()['active']
            
            cursor.execute('SELECT asset_type, COUNT(*) as count FROM hardware_assets GROUP BY asset_type')
            stats['hardware_by_type'] = [dict(row) for row in cursor.fetchall()]
            
            # Software statistics
            cursor.execute('SELECT COUNT(*) as total FROM software_assets')
            stats['total_software'] = cursor.fetchone()['total']
            
            cursor.execute('SELECT SUM(seats_total) as total_seats FROM software_assets')
            result = cursor.fetchone()
            stats['total_licenses'] = result['total_seats'] if result['total_seats'] else 0
            
            cursor.execute('SELECT SUM(seats_used) as used_seats FROM software_assets')
            result = cursor.fetchone()
            stats['used_licenses'] = result['used_seats'] if result['used_seats'] else 0
            
            # Network devices statistics
            cursor.execute('SELECT COUNT(*) as total FROM network_devices')
            stats['total_network_devices'] = cursor.fetchone()['total']
            
            cursor.execute("SELECT COUNT(*) as active FROM network_devices WHERE status='Active'")
            stats['active_network_devices'] = cursor.fetchone()['active']
            
            # Warranty expiring soon (next 30 days)
            cursor.execute('''
                SELECT COUNT(*) as expiring 
                FROM hardware_assets 
                WHERE warranty_expiry BETWEEN date('now') AND date('now', '+30 days')
            ''')
            stats['warranties_expiring'] = cursor.fetchone()['expiring']
            
            # Software licenses expiring soon
            cursor.execute('''
                SELECT COUNT(*) as expiring 
                FROM software_assets 
                WHERE expiry_date BETWEEN date('now') AND date('now', '+30 days')
            ''')
            stats['licenses_expiring'] = cursor.fetchone()['expiring']
            
            return stats


# Singleton instance
_db = None

def get_database():
    """Get or create database instance"""
    global _db
    if _db is None:
        _db = Database()
    return _db
