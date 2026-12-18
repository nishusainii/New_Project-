import getpass
import requests
import json

IP_ADDRESS = "10.31.5.171"
USERNAME = "nishusaini@am.amrita.edu"
GLPI_URL = f"https://{IP_ADDRESS}/apirest.php"

# If you have your App-Token, paste it here as a string, e.g. APP_TOKEN = "xyz..."
# If left as None, the script will ask you for it.
APP_TOKEN = None

def test_connection():
    global APP_TOKEN
    print("=" * 60)
    print("GLPI API Connection Test")
    print(f"Target Server : {GLPI_URL}")
    print(f"Username      : {USERNAME}")
    print("=" * 60)
    
    password = getpass.getpass("Enter your GLPI password: ")
    if not password:
        print("[-] Password cannot be empty.")
        return

    if not APP_TOKEN:
        APP_TOKEN = input("Enter your GLPI App-Token: ").strip()

    headers = {
        "Content-Type": "application/json",
        "App-Token": APP_TOKEN
    }
    
    url = f"{GLPI_URL}/initSession"
    print(f"\n[*] Authenticating at: {url} ...")
    
    try:
        response = requests.get(
            url, 
            auth=(USERNAME, password), 
            headers=headers, 
            timeout=10, 
            verify=False
        )
        
        if response.status_code == 200:
            data = response.json()
            session_token = data.get("session_token")
            print("\n" + "=" * 60)
            print("[+] SUCCESS! Logged in to GLPI successfully!")
            print(f"[+] Active Session Token: {session_token}")
            print("=" * 60)
            
            # Close session
            kill_headers = {**headers, "Session-Token": session_token}
            requests.get(f"{GLPI_URL}/killSession", headers=kill_headers, verify=False)
            print("[+] Test session closed cleanly.")
            return True
            
        elif response.status_code == 401:
            print(f"[-] Authentication Failed (HTTP 401): Incorrect password or user lacks API permission.")
            print(f"Details: {response.text}")
        elif response.status_code == 400:
            print(f"[-] HTTP 400: {response.text}")
        else:
            print(f"[-] Response [{response.status_code}]: {response.text}")
            
    except Exception as e:
        print(f"[-] Connection error: {e}")

if __name__ == "__main__":
    requests.packages.urllib3.disable_warnings()
    test_connection()
