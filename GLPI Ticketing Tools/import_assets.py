import csv
import getpass
import requests
import json

GLPI_URL = "https://10.31.5.171/apirest.php"
USERNAME = "nishusaini@am.amrita.edu"
CSV_FILE = "assets.csv"

# You can paste your App-Token here permanently once tested
APP_TOKEN = None

def run_import():
    global APP_TOKEN
    password = getpass.getpass(f"Enter GLPI password for {USERNAME}: ")
    if not password:
        print("[-] Password cannot be empty.")
        return

    if not APP_TOKEN:
        APP_TOKEN = input("Enter GLPI App-Token: ").strip()

    headers = {
        "Content-Type": "application/json",
        "App-Token": APP_TOKEN
    }
    
    print(f"\nConnecting to GLPI ({GLPI_URL})...")
    try:
        session_resp = requests.get(
            f"{GLPI_URL}/initSession", 
            auth=(USERNAME, password), 
            headers=headers,
            verify=False,
            timeout=10
        )
    except Exception as e:
        print(f"[-] Failed to connect: {e}")
        return
    
    if session_resp.status_code != 200:
        print(f"[-] Authentication failed ({session_resp.status_code}): {session_resp.text}")
        return

    session_token = session_resp.json().get("session_token")
    auth_headers = {**headers, "Session-Token": session_token}
    print("[+] Login successful! Starting CSV import...\n")

    try:
        with open(CSV_FILE, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                asset_type = row.get("asset_type", "Computer").strip().lower()
                name = row.get("name", "").strip()
                serial = row.get("serial", "").strip()
                inventory_num = row.get("inventory_number", "").strip()
                model = row.get("model", "").strip()
                location = row.get("location", "").strip()
                
                # GLPI Endpoint mapping:
                # "computer" -> /Computer
                # "switch" / "network" -> /NetworkEquipment
                endpoint = "NetworkEquipment" if "switch" in asset_type else "Computer"
                
                payload = {
                    "input": {
                        "name": name,
                        "serial": serial,
                        "otherserial": inventory_num,
                        "comment": f"Auto-imported. Model: {model} | Location: {location}"
                    }
                }
                
                post_url = f"{GLPI_URL}/{endpoint}"
                r = requests.post(post_url, headers=auth_headers, json=payload, verify=False)
                
                if r.status_code in (200, 201):
                    new_id = r.json().get("id")
                    print(f"  [+] Created {asset_type.upper()}: '{name}' -> GLPI ID #{new_id}")
                    count += 1
                else:
                    print(f"  [-] Failed to add '{name}': {r.status_code} - {r.text}")

        print(f"\n Finished! Total assets imported: {count}")

    finally:
        requests.get(f"{GLPI_URL}/killSession", headers=auth_headers, verify=False)
        print("[+] Session closed.")

if __name__ == "__main__":
    requests.packages.urllib3.disable_warnings()
    run_import()
