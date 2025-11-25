# IT Asset Management System

A comprehensive web-based IT Asset Management System for tracking hardware assets, software licenses, and network devices. Features automatic system scanning, inventory management, and detailed reporting.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## Features

### 📊 Dashboard
- Real-time statistics overview
- Asset distribution charts
- Expiration alerts for warranties and licenses
- Quick access to recent assets

### 💻 Hardware Asset Management
- Complete hardware inventory tracking
- Detailed specifications (CPU, RAM, storage, OS)
- Asset tagging and serial number tracking
- Location and assignment tracking
- Warranty management
- Automatic system scanning and import

### 📦 Software License Management
- Software license tracking
- Seat allocation and usage monitoring
- License expiration alerts
- Cost tracking
- Multiple license types (Perpetual, Subscription, Trial)

### 🌐 Network Device Management
- Network device inventory (routers, switches, firewalls, access points)
- IP and MAC address tracking
- Firmware version management
- Port count tracking
- Management URL links

### 🔍 System Scanner
- Automatic detection of current system hardware
- CPU, RAM, storage, and OS information extraction
- One-click import to asset database
- Cross-platform support (Windows, Linux, macOS)

### 📤 Export & Reporting
- CSV export functionality
- Comprehensive asset reports
- Audit logging for all changes

## Technology Stack

- **Backend**: Python 3.8+, Flask
- **Database**: SQLite (portable, no setup required)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Visualization**: Chart.js
- **System Info**: psutil library

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/it-asset-manager.git
cd it-asset-manager
```

2. **Create a virtual environment (recommended):**
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Linux/Mac:
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Run the application:**
```bash
python app.py
```

5. **Access the web interface:**
```
http://localhost:5000
```

## Usage

### Adding Hardware Assets

1. Navigate to **Hardware** section
2. Click **+ Add Hardware**
3. Fill in asset details:
   - Asset Tag (required, unique identifier)
   - Type (Desktop, Laptop, Server, etc.)
   - Manufacturer and Model
   - Network information (hostname, IP, MAC)
   - Location and assignment
   - Purchase and warranty dates
4. Click **Save Asset**

### Scanning Current System

1. Click **🔍 Scan This System** on the dashboard
2. Review detected hardware information
3. Click **Import This System** to add to inventory
4. System will automatically:
   - Generate unique asset tag
   - Detect CPU, RAM, storage
   - Identify OS and version
   - Capture network information

### Managing Software Licenses

1. Go to **Software** section
2. Add licenses with:
   - Software name and version
   - Vendor information
   - License type and key
   - Total seats and usage
   - Expiration dates
   - Cost tracking

### Tracking Network Devices

1. Navigate to **Network** section
2. Add devices (routers, switches, firewalls, etc.)
3. Track:
   - IP and MAC addresses
   - Firmware versions
   - Port configurations
   - Management interfaces

### Exporting Data

- Click **📤 Export** on any page
- Downloads CSV file with complete asset data
- Can be imported into spreadsheet applications

## Project Structure

```
it-asset-manager/
├── app.py                      # Flask application entry point
├── src/
│   ├── database.py            # Database models and operations
│   ├── asset_manager.py       # Asset CRUD operations
│   └── system_scanner.py      # Hardware detection and scanning
├── templates/
│   ├── index.html             # Dashboard
│   ├── hardware.html          # Hardware management
│   ├── software.html          # Software management
│   └── network.html           # Network devices
├── static/
│   ├── css/
│   │   └── style.css         # Application styles
│   └── js/
│       ├── dashboard.js       # Dashboard functionality
│       ├── hardware.js        # Hardware management
│       ├── software.js        # Software management
│       └── network.js         # Network management
├── data/
│   └── assets.db             # SQLite database (created automatically)
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Database Schema

### Hardware Assets
- Asset identification and tracking
- Specifications (CPU, RAM, storage)
- Network information
- Location and assignments
- Warranty information

### Software Assets
- License management
- Seat allocation
- Expiration tracking
- Cost management

### Network Devices
- Device inventory
- IP/MAC tracking
- Firmware management
- Port information

### Audit Log
- Complete change history
- User actions tracking
- Timestamps for all modifications

## API Documentation

### Hardware Endpoints

- `GET /api/hardware` - List all hardware assets
- `POST /api/hardware` - Create new hardware asset
- `GET /api/hardware/<id>` - Get specific hardware asset
- `PUT /api/hardware/<id>` - Update hardware asset
- `DELETE /api/hardware/<id>` - Delete hardware asset

### Software Endpoints

- `GET /api/software` - List all software licenses
- `POST /api/software` - Create new software license
- `GET /api/software/<id>` - Get specific software license
- `PUT /api/software/<id>` - Update software license
- `DELETE /api/software/<id>` - Delete software license

### Network Endpoints

- `GET /api/network` - List all network devices
- `POST /api/network` - Create new network device
- `GET /api/network/<id>` - Get specific network device
- `PUT /api/network/<id>` - Update network device
- `DELETE /api/network/<id>` - Delete network device

### System Scanner

- `POST /api/scan/system` - Scan current system
- `POST /api/scan/import` - Import scanned system

### Statistics

- `GET /api/statistics` - Get dashboard statistics

### Export

- `GET /api/export/hardware/csv` - Export hardware to CSV

## Security Considerations

- Database stored locally (SQLite)
- No external authentication by default
- Recommended to run on internal networks only
- Add authentication for production use
- Audit logging tracks all changes

## Future Enhancements

- [ ] User authentication and role-based access
- [ ] Maintenance scheduling and tracking
- [ ] Purchase order management
- [ ] Advanced reporting and analytics
- [ ] Email notifications for expirations
- [ ] Barcode/QR code generation
- [ ] Mobile app support
- [ ] Integration with Active Directory
- [ ] Network device auto-discovery (SNMP)
- [ ] API authentication (JWT tokens)

## Performance

- Handles thousands of assets efficiently
- SQLite optimized with indexes
- Responsive web interface
- Fast search and filtering
- Minimal resource usage (~50MB RAM)

## Troubleshooting

### Database locked error
- Close all connections to database
- Ensure only one instance of app is running

### System scanner not detecting information
- Run with appropriate permissions
- Some hardware info may not be available in virtual machines

### Port already in use
- Change port in `app.py`: `app.run(port=5001)`

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Flask for the web framework
- psutil for system information gathering
- Chart.js for data visualization
- SQLite for the embedded database

## Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**Note**: This system is designed for internal IT asset management. Always ensure compliance with your organization's data handling policies.
