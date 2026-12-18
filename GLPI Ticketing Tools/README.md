# GLPI Asset & Ticketing Automation Tools

Automated toolkit for managing and bulk importing assets (Computers, Switches, Network Devices, etc.) into the GLPI ticketing platform via the GLPI REST API.

---

## Folder Contents

- `web_test_login.py`: **(Recommended)** Tests standard web-session login directly using your normal username and password (requires **NO API key** or App-Token).
- `web_import_assets.py`: **(Recommended)** Bulk-imports devices from `computers.csv`, `servers.csv`, `network_devices.csv`, `monitors.csv`, `peripherals.csv`, `hard_drives.csv`, or `ram.csv` via standard GLPI web forms with CSRF management (requires **NO API key**).
- `computers.csv`: Inventory file matching the 30 fields of **Assets > Computers**.
- `servers.csv`: Inventory file matching the 17 fields of **Assets > Servers**.
- `network_devices.csv`: Inventory file matching the 29 fields of **Assets > Network devices**.
- `monitors.csv`: Inventory file matching the 28 fields of **Assets > Monitors**.
- `peripherals.csv`: Inventory file matching the 30 fields of **Assets > Peripherals**.
- `hard_drives.csv`: Inventory file matching the 10 fields of **Assets > Hard Drive**.
- `ram.csv`: Inventory file matching the 9 fields of **Assets > RAM**.
- `raid_controllers.csv`: Inventory file matching RAID Controller cards under **Assets > Raid controller**.

---

## Configuration

- **GLPI Server**: `https://10.31.5.171` (or `https://itsupport.cisai.in`)
- **Username**: `nishusaini@am.amrita.edu`
- **Password**: Prompted securely at runtime (never saved to disk).
- **API Key**: **NOT NEEDED** 

---

## How to Run (No API Needed)

### Step 1: Test Your Web Login
```bash
python3 web_test_login.py
```
Enter your standard GLPI password. It will confirm login and session creation.

### Step 2: Edit Your Inventory
Update `assets.csv` with your hardware:
```csv
asset_type,name,serial,inventory_number,model,location
Computer,DEL-PC-01,84738291,INV-1001,Dell OptiPlex 7090,Delhi Office - Floor 1
Switch,SW-CORE-01,FCW2210A0,INV-2001,Cisco Catalyst 9300,Server Room Rack A
```

### Step 3: Run the Web Import
```bash
py  python3 web_import_assets.py
```
All assets will be submitted and created in GLPI under **Assets > Computers** or **Assets > Network devices**.
