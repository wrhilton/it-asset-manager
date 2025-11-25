"""
System scanner for automatic hardware and software discovery
"""

import platform
import socket
import psutil
import uuid
from datetime import datetime


class SystemScanner:
    """Scan local system for hardware and software information"""
    
    @staticmethod
    def scan_current_system():
        """Scan the current system and return asset information"""
        
        system_info = {
            'hardware': SystemScanner.get_hardware_info(),
            'specs': SystemScanner.get_system_specs(),
            'network': SystemScanner.get_network_info(),
            'software': SystemScanner.get_installed_software()
        }
        
        return system_info
    
    @staticmethod
    def get_hardware_info():
        """Get basic hardware information"""
        try:
            hostname = socket.gethostname()
            
            # Generate asset tag from MAC address if not exists
            mac = ':'.join(['{:02x}'.format((uuid.getnode() >> elements) & 0xff)
                           for elements in range(0, 2*6, 2)][::-1])
            
            asset_tag = f"ASSET-{mac.replace(':', '')[-8:].upper()}"
            
            return {
                'asset_tag': asset_tag,
                'asset_type': SystemScanner._determine_asset_type(),
                'manufacturer': SystemScanner._get_manufacturer(),
                'model': platform.machine(),
                'serial_number': SystemScanner._get_serial_number(),
                'hostname': hostname,
                'mac_address': mac,
                'status': 'Active'
            }
        except Exception as e:
            return {'error': str(e)}
    
    @staticmethod
    def get_system_specs():
        """Get detailed system specifications"""
        try:
            # CPU Information
            cpu_info = {
                'cpu_model': platform.processor() or 'Unknown',
                'cpu_cores': psutil.cpu_count(logical=False),
            }
            
            # Memory Information
            memory = psutil.virtual_memory()
            cpu_info['ram_gb'] = round(memory.total / (1024**3))
            
            # Storage Information
            total_storage = 0
            storage_type = 'Unknown'
            
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    total_storage += usage.total
                    # Determine storage type (simplified)
                    if 'nvme' in partition.device.lower() or 'ssd' in partition.device.lower():
                        storage_type = 'SSD'
                    elif storage_type == 'Unknown':
                        storage_type = 'HDD'
                except:
                    continue
            
            cpu_info['storage_gb'] = round(total_storage / (1024**3))
            cpu_info['storage_type'] = storage_type
            
            # Operating System
            cpu_info['os_name'] = platform.system()
            cpu_info['os_version'] = platform.release()
            
            return cpu_info
        except Exception as e:
            return {'error': str(e)}
    
    @staticmethod
    def get_network_info():
        """Get network interface information"""
        try:
            network_info = []
            
            # Get all network interfaces
            interfaces = psutil.net_if_addrs()
            stats = psutil.net_if_stats()
            
            for interface_name, addresses in interfaces.items():
                if interface_name in stats:
                    is_up = stats[interface_name].isup
                    
                    for addr in addresses:
                        if addr.family == socket.AF_INET:  # IPv4
                            network_info.append({
                                'interface': interface_name,
                                'ip_address': addr.address,
                                'netmask': addr.netmask,
                                'status': 'Up' if is_up else 'Down'
                            })
            
            return network_info
        except Exception as e:
            return {'error': str(e)}
    
    @staticmethod
    def get_installed_software():
        """Get list of installed software (platform-specific)"""
        software_list = []
        
        try:
            system = platform.system()
            
            if system == 'Windows':
                software_list = SystemScanner._get_windows_software()
            elif system == 'Linux':
                software_list = SystemScanner._get_linux_software()
            elif system == 'Darwin':  # macOS
                software_list = SystemScanner._get_macos_software()
            
        except Exception as e:
            software_list.append({'error': str(e)})
        
        return software_list
    
    @staticmethod
    def _determine_asset_type():
        """Determine the type of asset"""
        system = platform.system()
        machine = platform.machine()
        
        if system == 'Windows':
            return 'Desktop' if 'AMD64' in machine or 'x86' in machine else 'Server'
        elif system == 'Linux':
            # Check if it's a server or desktop (simplified)
            try:
                with open('/proc/cpuinfo', 'r') as f:
                    if 'Xeon' in f.read():
                        return 'Server'
            except:
                pass
            return 'Desktop'
        elif system == 'Darwin':
            return 'Laptop' if 'MacBook' in platform.mac_ver()[0] else 'Desktop'
        
        return 'Unknown'
    
    @staticmethod
    def _get_manufacturer():
        """Get system manufacturer"""
        system = platform.system()
        
        if system == 'Windows':
            try:
                import subprocess
                result = subprocess.check_output(['wmic', 'computersystem', 'get', 'manufacturer'], 
                                               text=True)
                lines = result.strip().split('\n')
                if len(lines) > 1:
                    return lines[1].strip()
            except:
                pass
        elif system == 'Darwin':
            return 'Apple'
        elif system == 'Linux':
            try:
                with open('/sys/class/dmi/id/sys_vendor', 'r') as f:
                    return f.read().strip()
            except:
                pass
        
        return 'Unknown'
    
    @staticmethod
    def _get_serial_number():
        """Get system serial number"""
        system = platform.system()
        
        try:
            if system == 'Windows':
                import subprocess
                result = subprocess.check_output(['wmic', 'bios', 'get', 'serialnumber'], 
                                               text=True)
                lines = result.strip().split('\n')
                if len(lines) > 1:
                    return lines[1].strip()
            elif system == 'Linux':
                with open('/sys/class/dmi/id/product_serial', 'r') as f:
                    return f.read().strip()
            elif system == 'Darwin':
                import subprocess
                result = subprocess.check_output(['system_profiler', 'SPHardwareDataType'], 
                                               text=True)
                for line in result.split('\n'):
                    if 'Serial Number' in line:
                        return line.split(':')[1].strip()
        except:
            pass
        
        return 'Unknown'
    
    @staticmethod
    def _get_windows_software():
        """Get installed software on Windows"""
        software_list = []
        
        try:
            import winreg
            
            registry_paths = [
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
            ]
            
            for hkey, path in registry_paths:
                try:
                    registry_key = winreg.OpenKey(hkey, path)
                    
                    for i in range(0, winreg.QueryInfoKey(registry_key)[0]):
                        try:
                            subkey_name = winreg.EnumKey(registry_key, i)
                            subkey = winreg.OpenKey(registry_key, subkey_name)
                            
                            try:
                                name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                                version = winreg.QueryValueEx(subkey, "DisplayVersion")[0]
                                publisher = winreg.QueryValueEx(subkey, "Publisher")[0]
                                
                                software_list.append({
                                    'name': name,
                                    'version': version,
                                    'vendor': publisher
                                })
                            except:
                                pass
                            
                            winreg.CloseKey(subkey)
                        except:
                            continue
                    
                    winreg.CloseKey(registry_key)
                except:
                    continue
        except ImportError:
            software_list.append({'note': 'winreg not available'})
        
        return software_list[:50]  # Limit to 50 entries
    
    @staticmethod
    def _get_linux_software():
        """Get installed software on Linux"""
        software_list = []
        
        try:
            import subprocess
            
            # Try dpkg (Debian/Ubuntu)
            try:
                result = subprocess.check_output(['dpkg', '-l'], text=True)
                for line in result.split('\n')[5:]:  # Skip header
                    parts = line.split()
                    if len(parts) >= 3:
                        software_list.append({
                            'name': parts[1],
                            'version': parts[2],
                            'vendor': 'Unknown'
                        })
            except:
                pass
            
            # Try rpm (RedHat/CentOS)
            if not software_list:
                try:
                    result = subprocess.check_output(['rpm', '-qa'], text=True)
                    for line in result.split('\n'):
                        if line:
                            software_list.append({
                                'name': line,
                                'version': 'Unknown',
                                'vendor': 'Unknown'
                            })
                except:
                    pass
        except Exception as e:
            software_list.append({'error': str(e)})
        
        return software_list[:50]  # Limit to 50 entries
    
    @staticmethod
    def _get_macos_software():
        """Get installed software on macOS"""
        software_list = []
        
        try:
            import subprocess
            result = subprocess.check_output(['system_profiler', 'SPApplicationsDataType', '-json'], 
                                           text=True)
            import json
            data = json.loads(result)
            
            for app in data.get('SPApplicationsDataType', [])[:50]:
                software_list.append({
                    'name': app.get('_name', 'Unknown'),
                    'version': app.get('version', 'Unknown'),
                    'vendor': app.get('obtained_from', 'Unknown')
                })
        except Exception as e:
            software_list.append({'error': str(e)})
        
        return software_list
