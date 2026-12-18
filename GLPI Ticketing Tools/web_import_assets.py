import csv
import os
import re
import getpass
import requests
import sys

GLPI_BASE_URL = "https://10.31.5.171"
USERNAME = "nishusaini@am.amrita.edu"

def get_csrf_token(html_text):
    match = re.search(r'name=["\']_glpi_csrf_token["\']\s+value=["\']([^"\']+)["\']', html_text)
    if not match:
        match = re.search(r'property=["\']glpi:csrf_token["\']\s+content=["\']([^"\']+)["\']', html_text)
    return match.group(1) if match else None

def fetch_form_csrf(session, form_url, asset_label):
    """Fetch a GLPI asset form page and extract its CSRF token if the session is active."""
    r_form = session.get(form_url, timeout=15)
    if "index.php" in r_form.url or "error=" in r_form.url:
        print(f"  [-] Session invalid or not authenticated when loading form for {asset_label} ({r_form.url})")
        return None
    csrf_token = get_csrf_token(r_form.text)
    if not csrf_token:
        print(f"  [-] Failed to fetch CSRF token for {asset_label}")
        return None
    return csrf_token

def login_web_session(session, username, password):
    login_page_url = f"{GLPI_BASE_URL}/"
    login_post_url = f"{GLPI_BASE_URL}/front/login.php"
    print(f"[*] Accessing GLPI Web Portal: {login_page_url}")
    
    try:
        r_get = session.get(login_page_url, timeout=15)
    except Exception as e:
        print(f"[-] Failed to reach GLPI: {e}")
        return False

    csrf_token = get_csrf_token(r_get.text)
    if not csrf_token:
        print("[-] Could not retrieve CSRF token from login page.")
        return False

    user_match = re.search(r'id=["\']login_name["\']\s+name=["\']([^"\']+)["\']', r_get.text) or \
                 re.search(r'name=["\']([^"\']+)["\']\s+[^>]*id=["\']login_name["\']', r_get.text)
    pass_match = re.search(r'id=["\']login_password["\']\s+name=["\']([^"\']+)["\']', r_get.text) or \
                 re.search(r'name=["\']([^"\']+)["\']\s+[^>]*id=["\']login_password["\']', r_get.text)

    user_field = user_match.group(1) if user_match else "login_name"
    pass_field = pass_match.group(1) if pass_match else "login_password"

    payload = {
        "_glpi_csrf_token": csrf_token,
        user_field: username,
        pass_field: password,
        "noAUTO": "0",
        "redirect": "",
        "submit": ""
    }

    print("[*] Submitting credentials...")
    r_post = session.post(login_post_url, data=payload, timeout=15, allow_redirects=True)

    # Note: GLPI 401 failure pages contain /front/logout.php?noAUTO=1 ("Log in again"),
    # so require HTTP 200 away from login.php and without an auth alert.
    is_logged_in = (
        r_post.status_code == 200
        and "/front/login.php" not in r_post.url
        and "error=" not in r_post.url
        and (
            "front/central.php" in r_post.url
            or "front/helpdesk.html" in r_post.url
            or 'logout.php"' in r_post.text
            or "logout.php'" in r_post.text
        )
    )
    if is_logged_in:
        print("[+] Logged into GLPI web session successfully!")
        return True
    
    err_match = re.search(r'<div class=["\']alert alert-(?:danger|warning)[^>]*>(.*?)</div>\s*</div>\s*</div>', r_post.text, re.DOTALL)
    if not err_match:
        err_match = re.search(r'<div class=["\']alert alert-(?:danger|warning)[^>]*>(.*?)</div>', r_post.text, re.DOTALL)
    if err_match:
        msg = re.sub(r'<a\b[^>]*>.*?</a>', '', err_match.group(1), flags=re.DOTALL)
        msg = re.sub(r'<[^>]+>', ' ', msg)
        msg = re.sub(r'\s+', ' ', msg).strip()
        print(f"[-] Login failed (HTTP {r_post.status_code}): {msg}")
    else:
        print(f"[-] Login failed (HTTP {r_post.status_code}). Please check your credentials.")
    print("[*] Note: If you normally use 'Sign in with CISAI SSO', ensure a local GLPI password is set for this account.")
    return False

def add_peripheral(session, row):
    form_url = f"{GLPI_BASE_URL}/front/peripheral.form.php"
    name = row.get("name", "").strip()
    serial = row.get("serial_no") or row.get("serial") or ""
    inventory = row.get("inventory") or ""
    uuid = row.get("uuid", "").strip()
    brand = row.get("brand", "").strip()
    bill_to = row.get("bill_to", "").strip()
    made_in = row.get("made_in", "").strip()

    csrf_token = fetch_form_csrf(session, form_url, f"Peripheral '{name}'")
    if not csrf_token:
        return False

    specs = []
    if row.get("devices_types"): specs.append(f"Type: {row['devices_types']}")
    if row.get("manufacturers"): specs.append(f"Manufacturer: {row['manufacturers']}")
    if brand: specs.append(f"Brand: {brand}")
    if row.get("model"): specs.append(f"Model: {row['model']}")
    if row.get("model_no"): specs.append(f"Model No: {row['model_no']}")
    if row.get("locations"): specs.append(f"Location: {row['locations']}")
    if row.get("alternate_username"): specs.append(f"Alt User: {row['alternate_username']}")
    if row.get("asset_id"): specs.append(f"Asset ID: {row['asset_id']}")
    if row.get("status"): specs.append(f"Status: {row['status']}")
    if row.get("tech_verified"): specs.append(f"Tech Verified: {row['tech_verified']} (ID: {row.get('tech_id_no', '')})")
    if row.get("po_no"): specs.append(f"PO No: {row['po_no']} (Date: {row.get('po_date', '')})")
    if row.get("invoice_no"): specs.append(f"Invoice No: {row['invoice_no']} (Date: {row.get('invoice_date', '')})")
    if row.get("bill_date"): specs.append(f"Bill Date: {row['bill_date']} | Bill To: {bill_to}")
    if row.get("delivery_date"): specs.append(f"Delivery Date: {row['delivery_date']}")
    if row.get("warranty_start_date") or row.get("warranty_end_date"):
        specs.append(f"Warranty: {row.get('warranty_start_date', '')} to {row.get('warranty_end_date', '')}")
    if row.get("adp_start_date") or row.get("adp_end_date"):
        specs.append(f"ADP: {row.get('adp_start_date', '')} to {row.get('adp_end_date', '')}")
    if made_in: specs.append(f"Made in: {made_in}")

    user_comments = row.get("comments", "").strip()
    full_comment = "Imported Peripheral Record\n" + "\n".join(specs)
    if user_comments:
        full_comment += f"\n\nAdditional Notes:\n{user_comments}"

    payload = {
        "_glpi_csrf_token": csrf_token,
        "add": "Add",
        "name": name,
        "serial": serial,
        "otherserial": inventory,
        "brand": brand,
        "comment": full_comment,
    }

    for k, v in row.items():
        if k and k not in payload and v:
            payload[k] = v

    r_post = session.post(form_url, data=payload, timeout=15, allow_redirects=True)

    if r_post.status_code == 200 and ("successful" in r_post.text.lower() or "id=" in r_post.url or "form.php?id=" in r_post.text):
        print(f"  [+] Added Peripheral: '{name}' (Serial: {serial})")
        return True
    elif "alert alert-danger" in r_post.text:
        err_match = re.search(r'<div class=["\']alert alert-danger[^>]*>(.*?)</div>', r_post.text, re.DOTALL)
        err = re.sub(r'<[^>]+>', '', err_match.group(1)).strip() if err_match else "Form submission error"
        print(f"  [-] Error adding Peripheral '{name}': {err}")
        return False
    else:
        if f"id=" in r_post.url:
            print(f"  [+] Added Peripheral: '{name}'")
            return True
        print(f"  [?] Submitted Peripheral '{name}' (Status {r_post.status_code}).")
        return True

def add_network_device(session, row):
    form_url = f"{GLPI_BASE_URL}/front/networkequipment.form.php"
    name = row.get("name", "").strip()
    serial = row.get("serial_no") or row.get("serial") or ""
    inventory = row.get("inventory") or ""
    uuid = row.get("uuid", "").strip()
    mem = row.get("memory_mb", "").strip()
    snmp = row.get("snmp_credential", "").strip()

    csrf_token = fetch_form_csrf(session, form_url, f"Network Device '{name}'")
    if not csrf_token:
        return False

    specs = []
    if row.get("networking_equipment_types"): specs.append(f"Type: {row['networking_equipment_types']}")
    if row.get("manufacturers"): specs.append(f"Manufacturer: {row['manufacturers']}")
    if row.get("model"): specs.append(f"Model: {row['model']}")
    if row.get("model_no"): specs.append(f"Model No: {row['model_no']}")
    if row.get("locations"): specs.append(f"Location: {row['locations']}")
    if mem: specs.append(f"Memory: {mem} MB")
    if snmp: specs.append(f"SNMP: {snmp}")
    if row.get("system_description"): specs.append(f"System: {row['system_description']}")
    if row.get("asset_id"): specs.append(f"Asset ID: {row['asset_id']}")
    if row.get("status"): specs.append(f"Status: {row['status']}")
    if row.get("tech_verified"): specs.append(f"Tech Verified: {row['tech_verified']} (ID: {row.get('tech_id_no', '')})")
    if row.get("po_no"): specs.append(f"PO No: {row['po_no']} (Date: {row.get('po_date', '')})")
    if row.get("invoice_no"): specs.append(f"Invoice No: {row['invoice_no']} (Date: {row.get('invoice_date', '')})")
    if row.get("bill_date"): specs.append(f"Bill Date: {row['bill_date']}")
    if row.get("delivery_date"): specs.append(f"Delivery Date: {row['delivery_date']}")
    if row.get("warranty_start_date") or row.get("warranty_end_date"):
        specs.append(f"Warranty: {row.get('warranty_start_date', '')} to {row.get('warranty_end_date', '')}")

    user_comments = row.get("comments", "").strip()
    full_comment = "Imported Network Device Record\n" + "\n".join(specs)
    if user_comments:
        full_comment += f"\n\nAdditional Notes:\n{user_comments}"

    payload = {
        "_glpi_csrf_token": csrf_token,
        "add": "Add",
        "name": name,
        "serial": serial,
        "otherserial": inventory,
        "comment": full_comment,
    }

    for k, v in row.items():
        if k and k not in payload and v:
            payload[k] = v

    r_post = session.post(form_url, data=payload, timeout=15, allow_redirects=True)

    if r_post.status_code == 200 and ("successful" in r_post.text.lower() or "id=" in r_post.url or "form.php?id=" in r_post.text):
        print(f"  [+] Added Network Device: '{name}' (Serial: {serial})")
        return True
    elif "alert alert-danger" in r_post.text:
        err_match = re.search(r'<div class=["\']alert alert-danger[^>]*>(.*?)</div>', r_post.text, re.DOTALL)
        err = re.sub(r'<[^>]+>', '', err_match.group(1)).strip() if err_match else "Form submission error"
        print(f"  [-] Error adding Network Device '{name}': {err}")
        return False
    else:
        if f"id=" in r_post.url:
            print(f"  [+] Added Network Device: '{name}'")
            return True
        print(f"  [?] Submitted Network Device '{name}' (Status {r_post.status_code}).")
        return True

def add_monitor(session, row):
    form_url = f"{GLPI_BASE_URL}/front/monitor.form.php"
    name = row.get("name", "").strip()
    serial = row.get("serial_no") or row.get("serial") or ""
    inventory = row.get("inventory") or ""
    uuid = row.get("uuid", "").strip()
    size = row.get("size", "").strip()

    csrf_token = fetch_form_csrf(session, form_url, f"Monitor '{name}'")
    if not csrf_token:
        return False

    specs = []
    if row.get("model"): specs.append(f"Model: {row['model']}")
    if row.get("model_no"): specs.append(f"Model No: {row['model_no']}")
    if row.get("manufacturers"): specs.append(f"Manufacturer: {row['manufacturers']}")
    if row.get("monitor_type"): specs.append(f"Type: {row['monitor_type']}")
    if size: specs.append(f"Size: {size}\"")
    if row.get("ports"): specs.append(f"Ports: {row['ports']}")
    if row.get("locations"): specs.append(f"Location: {row['locations']}")
    if row.get("alternate_username"): specs.append(f"Alt User: {row['alternate_username']}")
    if row.get("asset_id"): specs.append(f"Asset ID: {row['asset_id']}")
    if row.get("status"): specs.append(f"Status: {row['status']}")
    if row.get("tech_verified"): specs.append(f"Tech Verified: {row['tech_verified']} (ID: {row.get('tech_id_no', '')})")
    if row.get("po_no"): specs.append(f"PO No: {row['po_no']} (Date: {row.get('po_date', '')})")
    if row.get("invoice_no"): specs.append(f"Invoice No: {row['invoice_no']} (Date: {row.get('invoice_date', '')})")
    if row.get("bill_date"): specs.append(f"Bill Date: {row['bill_date']}")
    if row.get("delivery_date"): specs.append(f"Delivery Date: {row['delivery_date']}")
    if row.get("warranty_start_date") or row.get("warranty_end_date"):
        specs.append(f"Warranty: {row.get('warranty_start_date', '')} to {row.get('warranty_end_date', '')}")
    if row.get("adp_start_date") or row.get("adp_end_date"):
        specs.append(f"ADP: {row.get('adp_start_date', '')} to {row.get('adp_end_date', '')}")

    user_comments = row.get("comments", "").strip()
    full_comment = "Imported Monitor Record\n" + "\n".join(specs)
    if user_comments:
        full_comment += f"\n\nAdditional Notes:\n{user_comments}"

    payload = {
        "_glpi_csrf_token": csrf_token,
        "add": "Add",
        "name": name,
        "serial": serial,
        "otherserial": inventory,
        "size": size,
        "comment": full_comment,
    }

    ports_str = (row.get("ports") or "").lower()
    if "hdmi" in ports_str: payload["have_hdmi"] = 1
    if "displayport" in ports_str or "dp" in ports_str: payload["have_displayport"] = 1
    if "dvi" in ports_str: payload["have_dvi"] = 1
    if "vga" in ports_str or "sub-d" in ports_str: payload["have_subd"] = 1
    if "speaker" in ports_str: payload["have_speaker"] = 1
    if "microphone" in ports_str: payload["have_micro"] = 1
    if "pivot" in ports_str: payload["have_pivot"] = 1
    if "bnc" in ports_str: payload["have_bnc"] = 1

    for k, v in row.items():
        if k and k not in payload and v:
            payload[k] = v

    r_post = session.post(form_url, data=payload, timeout=15, allow_redirects=True)

    if r_post.status_code == 200 and ("successful" in r_post.text.lower() or "id=" in r_post.url or "form.php?id=" in r_post.text):
        print(f"  [+] Added Monitor: '{name}' (Size: {size}\" | Serial: {serial})")
        return True
    elif "alert alert-danger" in r_post.text:
        err_match = re.search(r'<div class=["\']alert alert-danger[^>]*>(.*?)</div>', r_post.text, re.DOTALL)
        err = re.sub(r'<[^>]+>', '', err_match.group(1)).strip() if err_match else "Form submission error"
        print(f"  [-] Error adding Monitor '{name}': {err}")
        return False
    else:
        if f"id=" in r_post.url:
            print(f"  [+] Added Monitor: '{name}'")
            return True
        print(f"  [?] Submitted Monitor '{name}' (Status {r_post.status_code}).")
        return True

def add_hard_drive(session, row):
    form_url = f"{GLPI_BASE_URL}/front/harddriveasset.form.php"
    name = row.get("Name") or row.get("name", "").strip()
    make = row.get("Hard Drive Make") or row.get("hard_drive_make", "").strip()
    model = row.get("Hard Drive Model") or row.get("hard_drive_model", "").strip()
    serial = row.get("Hard Drive Serial Number") or row.get("hard_drive_serial_number") or row.get("serial") or ""
    healthy = row.get("Hard Drive Healthy (Yes/No)") or row.get("hard_drive_healthy", "Yes").strip()
    w_start = row.get("Hard Drive Warranty Start Date") or row.get("hard_drive_warranty_start_date", "").strip()
    w_end = row.get("Hard Drive Warranty End Date") or row.get("hard_drive_warranty_end_date", "").strip()
    alert_enabled = row.get("Hard Drive Health Alert Enabled in Home Page (Yes/No)") or row.get("hard_drive_health_alert_enabled", "No").strip()
    status = row.get("Status") or row.get("status", "").strip()
    comments = row.get("Comments") or row.get("comments", "").strip()

    csrf_token = fetch_form_csrf(session, form_url, f"Hard Drive '{name}'")
    if not csrf_token:
        return False

    specs = []
    if make: specs.append(f"Make: {make}")
    if model: specs.append(f"Model: {model}")
    if serial: specs.append(f"Serial: {serial}")
    if healthy: specs.append(f"Healthy: {healthy}")
    if w_start or w_end: specs.append(f"Warranty: {w_start} to {w_end}")
    if alert_enabled: specs.append(f"Alert in Home Page: {alert_enabled}")
    if status: specs.append(f"Status: {status}")

    full_comment = "Imported Hard Drive Asset\n" + "\n".join(specs)
    if comments:
        full_comment += f"\n\nNotes:\n{comments}"

    payload = {
        "_glpi_csrf_token": csrf_token,
        "add": "Add",
        "name": name,
        "serial": serial,
        "comment": full_comment,
    }

    for k, v in row.items():
        if k and k not in payload and v:
            payload[k] = v

    r_post = session.post(form_url, data=payload, timeout=15, allow_redirects=True)

    if r_post.status_code == 200 and ("successful" in r_post.text.lower() or "id=" in r_post.url or "form.php?id=" in r_post.text):
        print(f"  [+] Added Hard Drive: '{name}' ({make} {model} | Serial: {serial})")
        return True
    elif "alert alert-danger" in r_post.text:
        err_match = re.search(r'<div class=["\']alert alert-danger[^>]*>(.*?)</div>', r_post.text, re.DOTALL)
        err = re.sub(r'<[^>]+>', '', err_match.group(1)).strip() if err_match else "Form submission error"
        print(f"  [-] Error adding Hard Drive '{name}': {err}")
        return False
    else:
        if f"id=" in r_post.url:
            print(f"  [+] Added Hard Drive: '{name}'")
            return True
        print(f"  [?] Submitted Hard Drive '{name}' (Status {r_post.status_code}).")
        return True

def add_ram(session, row):
    form_url = f"{GLPI_BASE_URL}/front/ramasset.form.php"
    name = row.get("name", "").strip()
    size = row.get("ram_size", "").strip()
    ram_type = row.get("ram_type", "").strip()
    speed = row.get("speed", "").strip()
    modules = row.get("number_of_modules", "1").strip()
    manufacturer = row.get("manufacturer", "").strip()
    serial = row.get("serial_number") or row.get("serial") or ""
    status = row.get("status", "").strip()
    comments = row.get("comments", "").strip()

    csrf_token = fetch_form_csrf(session, form_url, f"RAM '{name}'")
    if not csrf_token:
        return False

    specs = []
    if size: specs.append(f"Size: {size}")
    if ram_type: specs.append(f"Type: {ram_type}")
    if speed: specs.append(f"Speed: {speed}")
    if modules: specs.append(f"Modules: {modules}")
    if manufacturer: specs.append(f"Manufacturer: {manufacturer}")
    if status: specs.append(f"Status: {status}")

    full_comment = "Imported RAM Asset\n" + "\n".join(specs)
    if comments:
        full_comment += f"\n\nNotes:\n{comments}"

    payload = {
        "_glpi_csrf_token": csrf_token,
        "add": "Add",
        "name": name,
        "serial": serial,
        "comment": full_comment,
    }

    for k, v in row.items():
        if k and k not in payload and v:
            payload[k] = v

    r_post = session.post(form_url, data=payload, timeout=15, allow_redirects=True)

    if r_post.status_code == 200 and ("successful" in r_post.text.lower() or "id=" in r_post.url or "form.php?id=" in r_post.text):
        print(f"  [+] Added RAM: '{name}' ({size} {ram_type} | Serial: {serial})")
        return True
    elif "alert alert-danger" in r_post.text:
        err_match = re.search(r'<div class=["\']alert alert-danger[^>]*>(.*?)</div>', r_post.text, re.DOTALL)
        err = re.sub(r'<[^>]+>', '', err_match.group(1)).strip() if err_match else "Form submission error"
        print(f"  [-] Error adding RAM '{name}': {err}")
        return False
    else:
        if f"id=" in r_post.url:
            print(f"  [+] Added RAM: '{name}'")
            return True
        print(f"  [?] Submitted RAM '{name}' (Status {r_post.status_code}).")

def add_raid_controller(session, row):
    form_url = f"{GLPI_BASE_URL}/front/raidcontrollerasset.form.php"
    name = (row.get("Name") or row.get("name") or "").strip()
    manufacturers = (row.get("Manufacturer") or row.get("manufacturers") or "").strip()
    serial = (row.get("Serial Number") or row.get("serial_no") or row.get("serial") or "").strip()
    model = (row.get("Model Number") or row.get("model_no") or row.get("model") or "").strip()
    w_start = (row.get("Warranty Start Date") or row.get("warranty_start_date") or "").strip()
    w_end = (row.get("Warranty End Date") or row.get("warranty_end_date") or "").strip()
    healthy = (row.get("Healthy (Yes/No)") or row.get("healthy") or "").strip()
    added_bbu = (row.get("Added BBU (Yes/No)") or row.get("added_bbu") or "").strip()
    asset_id = (row.get("Asset Id") or row.get("Asset ID") or row.get("asset_id") or "").strip()
    status = (row.get("Status") or row.get("status") or "").strip()
    locations = (row.get("locations") or row.get("Location") or "").strip()
    tech_verified = (row.get("tech_verified") or "").strip()
    tech_id_no = (row.get("tech_id_no") or "").strip()
    user_comments = (row.get("Comments") or row.get("comments") or "").strip()

    csrf_token = fetch_form_csrf(session, form_url, f"RAID Controller '{name}'")
    if not csrf_token:
        return False

    specs = []
    if manufacturers: specs.append(f"Manufacturer: {manufacturers}")
    if model: specs.append(f"Model Number: {model}")
    if serial: specs.append(f"Serial Number: {serial}")
    if w_start or w_end: specs.append(f"Warranty: {w_start} to {w_end}")
    if healthy: specs.append(f"Healthy: {healthy}")
    if added_bbu: specs.append(f"Added BBU: {added_bbu}")
    if asset_id: specs.append(f"Asset Id: {asset_id}")
    if status: specs.append(f"Status: {status}")
    if locations: specs.append(f"Location: {locations}")
    if tech_verified: specs.append(f"Tech Verified: {tech_verified} (ID: {tech_id_no})")

    full_comment = "Imported RAID Controller Asset\n" + "\n".join(specs)
    if user_comments:
        full_comment += f"\n\nNotes:\n{user_comments}"

    payload = {
        "_glpi_csrf_token": csrf_token,
        "add": "Add",
        "name": name,
        "serial": serial,
        "otherserial": asset_id,
        "comment": full_comment,
    }

    for k, v in row.items():
        if k and k not in payload and v:
            payload[k] = v

    r_post = session.post(form_url, data=payload, timeout=15, allow_redirects=True)

    if r_post.status_code == 200 and ("successful" in r_post.text.lower() or "id=" in r_post.url or "form.php?id=" in r_post.text):
        print(f"  [+] Added RAID Controller: '{name}' (Serial: {serial})")
        return True
    elif "alert alert-danger" in r_post.text:
        err_match = re.search(r'<div class=["\']alert alert-danger[^>]*>(.*?)</div>', r_post.text, re.DOTALL)
        err = re.sub(r'<[^>]+>', '', err_match.group(1)).strip() if err_match else "Form submission error"
        print(f"  [-] Error adding RAID Controller '{name}': {err}")
        return False
    else:
        if f"id=" in r_post.url:
            print(f"  [+] Added RAID Controller: '{name}'")
            return True
        print(f"  [?] Submitted RAID Controller '{name}' (Status {r_post.status_code}).")
        return True

def add_server(session, row):
    form_url = f"{GLPI_BASE_URL}/front/server.form.php?id=-1&withtemplate=2"
    post_url = f"{GLPI_BASE_URL}/front/server.form.php"
    
    hostname = (row.get("Host Name") or row.get("host_name") or row.get("name") or "").strip()
    serial = (row.get("Serial Number") or row.get("serial_number") or row.get("serial") or "").strip()
    ip = (row.get("IP Address") or row.get("ip_address") or "").strip()
    asset_id = (row.get("Asset ID") or row.get("asset_id") or "").strip()
    make = (row.get("Make") or row.get("make") or "").strip()
    model = (row.get("Model") or row.get("model") or "").strip()
    location = (row.get("Location") or row.get("location") or "").strip()
    city = (row.get("City") or row.get("city") or "").strip()
    customer_project = (row.get("Customer / Project") or row.get("customer_project") or "").strip()
    project_owner = (row.get("Project Owner") or row.get("project_owner") or "").strip()
    person_responsible = (row.get("Person Responsible") or row.get("person_responsible") or "").strip()
    po_number = (row.get("PO Number") or row.get("po_number") or "").strip()
    invoice_number = (row.get("Invoice Number") or row.get("invoice_number") or "").strip()
    invoice_date = (row.get("Invoice Date") or row.get("invoice_date") or "").strip()
    w_start = (row.get("Warranty Start Date") or row.get("warranty_start_date") or "").strip()
    w_end = (row.get("Warranty End Date") or row.get("warranty_end_date") or "").strip()
    desc = (row.get("Description") or row.get("description") or "").strip()
    
    csrf_token = fetch_form_csrf(session, form_url, f"server '{hostname}'")
    if not csrf_token:
        return False

    specs = []
    if ip: specs.append(f"IP: {ip}")
    if asset_id: specs.append(f"Asset ID: {asset_id}")
    if make: specs.append(f"Make: {make}")
    if model: specs.append(f"Model: {model}")
    if location: specs.append(f"Location: {location}")
    if city: specs.append(f"City: {city}")
    if customer_project: specs.append(f"Project: {customer_project}")
    if project_owner: specs.append(f"Project Owner: {project_owner}")
    if person_responsible: specs.append(f"Person Responsible: {person_responsible}")
    if po_number: specs.append(f"PO Number: {po_number}")
    if invoice_number or invoice_date: specs.append(f"Invoice: {invoice_number} (Date: {invoice_date})")
    if w_start or w_end:
        specs.append(f"Warranty: {w_start} to {w_end}")

    full_comment = "Imported Server Record\n" + "\n".join(specs)
    if desc:
        full_comment += f"\n\nDescription:\n{desc}"

    payload = {
        "_glpi_csrf_token": csrf_token,
        "add": "Add",
        "name": hostname,
        "serial": serial,
        "otherserial": asset_id,
        "comment": full_comment,
    }

    for k, v in row.items():
        if k and k not in payload and v:
            payload[k] = v

    r_post = session.post(post_url, data=payload, timeout=15, allow_redirects=True)

    if r_post.status_code == 200 and ("successful" in r_post.text.lower() or "id=" in r_post.url or "form.php?id=" in r_post.text):
        print(f"  [+] Added Server: '{hostname}' (IP: {ip} | Serial: {serial})")
        return True
    elif "alert alert-danger" in r_post.text:
        err_match = re.search(r'<div class=["\']alert alert-danger[^>]*>(.*?)</div>', r_post.text, re.DOTALL)
        err = re.sub(r'<[^>]+>', '', err_match.group(1)).strip() if err_match else "Form submission error"
        print(f"  [-] Error adding server '{hostname}': {err}")
        return False
    else:
        if f"id=" in r_post.url:
            print(f"  [+] Added Server: '{hostname}'")
            return True
        print(f"  [?] Submitted Server '{hostname}' (Status {r_post.status_code}).")
        return True

def add_computer(session, row):
    form_url = f"{GLPI_BASE_URL}/front/computer.form.php"
    name = row.get("name", "").strip()
    serial = row.get("serial_no") or row.get("serial") or ""
    inventory = row.get("inventory") or row.get("inventory_number") or ""
    uuid = row.get("uuid", "").strip()
    
    csrf_token = fetch_form_csrf(session, form_url, f"computer '{name}'")
    if not csrf_token:
        return False

    specs = []
    if row.get("model"): specs.append(f"Model: {row['model']}")
    if row.get("model_no"): specs.append(f"Model No: {row['model_no']}")
    if row.get("manufacturers"): specs.append(f"Manufacturer: {row['manufacturers']}")
    if row.get("computer_types"): specs.append(f"Type: {row['computer_types']}")
    if row.get("processor"): specs.append(f"Processor: {row['processor']}")
    if row.get("ram"): specs.append(f"RAM: {row['ram']}")
    if row.get("locations"): specs.append(f"Location: {row['locations']}")
    if row.get("alternate_username"): specs.append(f"Alt User: {row['alternate_username']}")
    if row.get("asset_id"): specs.append(f"Asset ID: {row['asset_id']}")
    if row.get("status"): specs.append(f"Status: {row['status']}")
    if row.get("tech_verified"): specs.append(f"Tech Verified: {row['tech_verified']} (ID: {row.get('tech_id_no', '')})")
    if row.get("po_no"): specs.append(f"PO No: {row['po_no']} (Date: {row.get('po_date', '')})")
    if row.get("invoice_no"): specs.append(f"Invoice No: {row['invoice_no']} (Date: {row.get('invoice_date', '')})")
    if row.get("bill_date"): specs.append(f"Bill Date: {row['bill_date']} | Bill To: {row.get('bill_to', '')}")
    if row.get("delivery_date"): specs.append(f"Delivery Date: {row['delivery_date']}")
    if row.get("warranty_start_date") or row.get("warranty_end_date"):
        specs.append(f"Warranty: {row.get('warranty_start_date', '')} to {row.get('warranty_end_date', '')}")
    if row.get("adp_start_date") or row.get("adp_end_date"):
        specs.append(f"ADP: {row.get('adp_start_date', '')} to {row.get('adp_end_date', '')}")
    if row.get("made_in"): specs.append(f"Made in: {row['made_in']}")
    if row.get("update_source"): specs.append(f"Source: {row['update_source']}")

    user_comments = row.get("comments", "").strip()
    full_comment = "Imported Computer Record\n" + "\n".join(specs)
    if user_comments:
        full_comment += f"\n\nAdditional Notes:\n{user_comments}"

    payload = {
        "_glpi_csrf_token": csrf_token,
        "add": "Add",
        "name": name,
        "serial": serial,
        "otherserial": inventory,
        "uuid": uuid,
        "comment": full_comment,
    }

    for k, v in row.items():
        if k and k not in payload and v:
            payload[k] = v

    r_post = session.post(form_url, data=payload, timeout=15, allow_redirects=True)

    if r_post.status_code == 200 and ("successful" in r_post.text.lower() or "id=" in r_post.url or "form.php?id=" in r_post.text):
        print(f"  [+] Added Computer: '{name}' (Serial: {serial})")
        return True
    elif "alert alert-danger" in r_post.text:
        err_match = re.search(r'<div class=["\']alert alert-danger[^>]*>(.*?)</div>', r_post.text, re.DOTALL)
        err = re.sub(r'<[^>]+>', '', err_match.group(1)).strip() if err_match else "Form submission error"
        print(f"  [-] Error adding '{name}': {err}")
        return False
    else:
        if f"id=" in r_post.url:
            print(f"  [+] Added Computer: '{name}'")
            return True
        print(f"  [?] Submitted '{name}' (Status {r_post.status_code}).")
        return True

def add_printer(session, row):
    form_url = f"{GLPI_BASE_URL}/front/printer.form.php"
    name = row.get("name") or row.get("Name") or ""
    serial = row.get("serial_no") or row.get("serial") or row.get("Serial No") or row.get("Serial") or ""
    inventory = row.get("inventory") or row.get("Inventory") or row.get("inventory_number") or ""
    model = row.get("model") or row.get("Model") or ""
    model_no = row.get("model_no") or row.get("Model No") or ""
    mfg = row.get("manufacturers") or row.get("Manufacturers") or ""
    ptype = row.get("printer_types") or row.get("Printer Types") or ""
    loc = row.get("locations") or row.get("Locations") or ""
    status = row.get("status") or row.get("Status") or ""
    user_comments = row.get("comments") or row.get("Comments") or ""
    sys_desc = row.get("system_description") or row.get("System description") or ""
    tech_ver = row.get("tech_verified") or row.get("Tech verified") or ""
    tech_id = row.get("tech_id_no") or row.get("Tech Id no") or ""

    csrf_token = fetch_form_csrf(session, form_url, f"Printer '{name}'")
    if not csrf_token:
        return False

    specs = []
    if mfg: specs.append(f"Manufacturer: {mfg}")
    if model: specs.append(f"Model: {model}")
    if model_no: specs.append(f"Model No: {model_no}")
    if ptype: specs.append(f"Type: {ptype}")
    if loc: specs.append(f"Location: {loc}")
    if status: specs.append(f"Status: {status}")
    if tech_ver: specs.append(f"Tech Verified: {tech_ver} (ID: {tech_id})")
    if row.get("delivery_date") or row.get("Delivery Date"):
        specs.append(f"Delivery Date: {row.get('delivery_date') or row.get('Delivery Date')}")

    full_comment = "Imported Printer Record\n" + "\n".join(specs)
    if user_comments:
        full_comment += f"\n\nAdditional Notes:\n{user_comments}"
    if sys_desc:
        full_comment += f"\n\nSystem Description:\n{sys_desc}"

    payload = {
        "_glpi_csrf_token": csrf_token,
        "add": "Add",
        "name": name,
        "serial": serial,
        "otherserial": inventory,
        "comment": full_comment,
        "have_usb": 1,
        "have_ethernet": 1,
    }

    for k, v in row.items():
        if k and k.lower() not in [x.lower() for x in payload.keys()] and v:
            payload[k] = v

    r_post = session.post(form_url, data=payload, timeout=15, allow_redirects=True)

    if r_post.status_code == 200 and ("successful" in r_post.text.lower() or "id=" in r_post.url or "form.php?id=" in r_post.text):
        print(f"  [+] Added Printer: '{name}' (Serial: {serial})")
        return True
    elif "alert alert-danger" in r_post.text:
        err_match = re.search(r'<div class=["\']alert alert-danger[^>]*>(.*?)</div>', r_post.text, re.DOTALL)
        err = re.sub(r'<[^>]+>', '', err_match.group(1)).strip() if err_match else "Form submission error"
        print(f"  [-] Error adding Printer '{name}': {err}")
        return False
    else:
        if f"id=" in r_post.url:
            print(f"  [+] Added Printer: '{name}'")
            return True
        print(f"  [?] Submitted Printer '{name}' (Status {r_post.status_code}).")
        return True

def run_import():
    csv_file = None
    if len(sys.argv) > 1:
        csv_file = sys.argv[1]
    else:
        print("Available CSV files:")
        candidates = [f for f in ["HardDrive.csv", "hard drive.csv", "hard_drives.csv", "hard_drive.csv", "Servers.csv", "servers.csv", "printers.csv", "printer.csv", "Raid Controller.csv", "raid_controllers.csv", "computers.csv", "computer.csv", "network_devices.csv", "monitors.csv", "peripherals.csv", "ram.csv", "assets.csv"] if os.path.exists(f)]
        for idx, f in enumerate(candidates, 1):
            print(f"  [{idx}] {f}")
        if candidates:
            choice = input(f"Select file [default 1: {candidates[0]}]: ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(candidates):
                csv_file = candidates[int(choice) - 1]
            else:
                csv_file = candidates[0]
        else:
            print("[-] No CSV files found.")
            return

    asset_mode = "COMPUTERS"
    lower_name = csv_file.lower()
    if "printer" in lower_name:
        asset_mode = "PRINTERS"
    elif "raid" in lower_name:
        asset_mode = "RAID_CONTROLLERS"
    elif "peripheral" in lower_name:
        asset_mode = "PERIPHERALS"
    elif "network" in lower_name or "switch" in lower_name:
        asset_mode = "NETWORK_DEVICES"
    elif "monitor" in lower_name:
        asset_mode = "MONITORS"
    elif "hard" in lower_name or "hdd" in lower_name or "disk" in lower_name:
        asset_mode = "HARD_DRIVES"
    elif "ram" in lower_name:
        asset_mode = "RAM"
    elif "server" in lower_name:
        asset_mode = "SERVERS"

    print("=" * 65)
    print(f"GLPI Asset Importer (Web-Session Mode - No API Key Needed)")
    print(f"Target Portal: {GLPI_BASE_URL}")
    print(f"Username     : {USERNAME}")
    print(f"Importing    : {csv_file} ({asset_mode})")
    print("=" * 65)

    password = getpass.getpass(f"Enter GLPI password for {USERNAME}: ")
    if not password:
        print("[-] Password cannot be empty.")
        return

    session = requests.Session()
    session.verify = False

    if not login_web_session(session, USERNAME, password):
        return

    print(f"\n[*] Reading '{csv_file}' and importing...\n")
    success_count = 0
    total_count = 0

    try:
        with open(csv_file, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                total_count += 1
                if asset_mode == "PRINTERS":
                    if add_printer(session, row):
                        success_count += 1
                elif asset_mode == "RAID_CONTROLLERS":
                    if add_raid_controller(session, row):
                        success_count += 1
                elif asset_mode == "PERIPHERALS":
                    if add_peripheral(session, row):
                        success_count += 1
                elif asset_mode == "NETWORK_DEVICES":
                    if add_network_device(session, row):
                        success_count += 1
                elif asset_mode == "MONITORS":
                    if add_monitor(session, row):
                        success_count += 1
                elif asset_mode == "HARD_DRIVES":
                    if add_hard_drive(session, row):
                        success_count += 1
                elif asset_mode == "RAM":
                    if add_ram(session, row):
                        success_count += 1
                elif asset_mode == "SERVERS":
                    if add_server(session, row):
                        success_count += 1
                else:
                    if add_computer(session, row):
                        success_count += 1

        print("\n" + "=" * 65)
        print(f"[+] Finished! Successfully imported: {success_count}/{total_count} records.")
        print("=" * 65)

    finally:
        try:
            session.get(f"{GLPI_BASE_URL}/front/logout.php", timeout=5)
            print("[*] Logged out cleanly.")
        except Exception:
            pass

if __name__ == "__main__":
    requests.packages.urllib3.disable_warnings()
    run_import()
