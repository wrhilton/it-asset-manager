# Quick Start Guide - IT Asset Management System

## Installation (5 minutes)

### Step 1: Install Dependencies
```cmd
cd it-asset-manager
pip install -r requirements.txt
```

### Step 2: Run the Application
```cmd
python app.py
```

### Step 3: Open Browser
Navigate to: `http://localhost:5000`

## First Steps

### 1. Scan Your Current System
- Click **"🔍 Scan This System"** on the dashboard
- Review the detected hardware information
- Click **"Import This System"** to add it to your inventory

### 2. Add Hardware Assets
- Go to **Hardware** tab
- Click **"+ Add Hardware"**
- Fill in the form and save

### 3. Add Software Licenses
- Go to **Software** tab
- Click **"+ Add Software"**
- Enter license details

### 4. Add Network Devices
- Go to **Network** tab
- Click **"+ Add Device"**
- Enter device information

## Key Features to Explore

### Dashboard
- View statistics at a glance
- See charts of asset distribution
- Check for expiring warranties/licenses

### Search & Filter
- Use search boxes to find specific assets
- Filter by type, status, or location
- Quick access to what you need

### Export Data
- Click **"📤 Export"** to download CSV
- Import into Excel or other tools
- Generate reports

## Tips

- **Asset Tags**: Use a consistent naming convention (e.g., DESK-001, SERV-001)
- **Regular Scans**: Run system scans periodically to keep inventory up-to-date
- **Warranty Tracking**: Set warranty expiry dates to get alerts
- **Software Seats**: Track license usage to avoid over-allocation

## Common Tasks

### Update an Asset
1. Find the asset in the list
2. Click **"Edit"**
3. Modify details
4. Click **"Save"**

### Delete an Asset
1. Find the asset
2. Click **"Delete"**
3. Confirm deletion

### Check Expiring Items
- Dashboard shows count of items expiring in next 30 days
- Includes both warranties and software licenses

## Troubleshooting

**Can't install psutil?**
- On Windows: Install Microsoft C++ Build Tools
- On Linux: `sudo apt-get install python3-dev`

**Database error?**
- The database is created automatically in `data/assets.db`
- Make sure the `data/` folder exists

**Port 5000 in use?**
- Edit `app.py` and change port: `app.run(port=5001)`

## Next Steps

1. Add all your current assets
2. Set up warranty and license expiration dates
3. Assign assets to users/departments
4. Export data for backup
5. Customize for your organization's needs

## Support

Check README.md for:
- Detailed documentation
- API endpoints
- Database schema
- Advanced features

Enjoy managing your IT assets! 🎉
