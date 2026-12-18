#!/usr/bin/env python3
"""
NetBox Community Portal Automation using Standard Library (urllib)
Updates AIMS FBd Rack with 3 Switches.
"""

import sys
import json
import urllib.request
import urllib.parse
import http.cookiejar
import re

NETBOX_URL = "http://10.40.172.109:8000"

class NetBoxClient:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")
        self.cookie_jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cookie_jar))
        self.csrf_token = None

    def _get_cookie(self, name):
        for cookie in self.cookie_jar:
            if cookie.name == name:
                return cookie.value
        return None

    def get(self, path, params=None):
        url = f"{self.base_url}{path}"
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        if self.csrf_token:
            req.add_header("X-CSRFToken", self.csrf_token)
            req.add_header("Referer", f"{self.base_url}/")
        try:
            with self.opener.open(req, timeout=8) as resp:
                data = resp.read().decode("utf-8")
                csrf = self._get_cookie("csrftoken")
                if csrf:
                    self.csrf_token = csrf
                return resp.status, resp.headers, data
        except urllib.error.HTTPError as e:
            return e.code, e.headers, e.read().decode("utf-8")
        except Exception as e:
            print(f"[-] GET error on {url}: {e}")
            return 0, {}, str(e)

    def post(self, path, data=None, is_json=False):
        url = f"{self.base_url}{path}"
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Referer": f"{self.base_url}/"
        }
        if self.csrf_token:
            headers["X-CSRFToken"] = self.csrf_token

        if is_json:
            encoded_data = json.dumps(data).encode("utf-8")
            headers["Content-Type"] = "application/json"
        else:
            encoded_data = urllib.parse.urlencode(data).encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded"

        req = urllib.request.Request(url, data=encoded_data, headers=headers, method="POST")
        try:
            with self.opener.open(req, timeout=8) as resp:
                body = resp.read().decode("utf-8")
                csrf = self._get_cookie("csrftoken")
                if csrf:
                    self.csrf_token = csrf
                return resp.status, resp.headers, body
        except urllib.error.HTTPError as e:
            return e.code, e.headers, e.read().decode("utf-8")
        except Exception as e:
            print(f"[-] POST error on {url}: {e}")
            return 0, {}, str(e)

    def login(self, username, password):
        print(f"[*] Accessing NetBox login at {self.base_url}/login/ ...")
        status, headers, body = self.get("/login/")
        if status != 200:
            print(f"[-] Unable to load login page. HTTP {status}")
            return False

        # Extract csrf token from cookie or HTML
        csrf = self._get_cookie("csrftoken")
        if not csrf:
            match = re.search(r'name=["\']csrfmiddlewaretoken["\']\s+value=["\']([^"\']+)["\']', body)
            if match:
                csrf = match.group(1)
        
        if not csrf:
            print("[-] Could not locate CSRF token.")
            return False

        self.csrf_token = csrf
        payload = {
            "csrfmiddlewaretoken": csrf,
            "username": username,
            "password": password,
            "next": "/"
        }
        
        print(f"[*] Authenticating as '{username}'...")
        post_status, post_headers, post_body = self.post("/login/", payload, is_json=False)
        
        sessionid = self._get_cookie("sessionid")
        if sessionid:
            print("[+] Login Successful! Authenticated session established.")
            return True
        else:
            print("[-] Login failed. Session cookie not set. Check credentials.")
            return False

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 update_netbox_aims_fbd.py <username> <password>")
        sys.exit(1)

    username = sys.argv[1]
    password = sys.argv[2]

    nb = NetBoxClient(NETBOX_URL)
    if not nb.login(username, password):
        sys.exit(1)

    # 1. Search for Racks
    print("\n[*] Querying Racks in NetBox API...")
    status, _, body = nb.get("/api/dcim/racks/")
    if status != 200:
        print(f"[-] Failed to query /api/dcim/racks/: HTTP {status} - {body}")
        sys.exit(1)

    racks = json.loads(body).get("results", [])
    print(f"[+] Total Racks found: {len(racks)}")
    target_rack = None
    for r in racks:
        r_name = r.get("name", "")
        s_name = r.get("site", {}).get("name", "")
        print(f"    - ID: {r.get('id'):<3} | Rack: {r_name:<20} | Site: {s_name:<20} | U-Height: {r.get('u_height')}")
        if any(term in r_name.lower() for term in ["fbd", "aims", "faridabad"]) or any(term in s_name.lower() for term in ["fbd", "aims", "faridabad"]):
            target_rack = r

    if not target_rack and racks:
        print("[!] Specific 'AIMS FBd' filter didn't match directly. Reviewing all available racks above.")
    elif target_rack:
        print(f"\n[+] Matched Target Rack: '{target_rack.get('name')}' (ID: {target_rack.get('id')}) at Site '{target_rack.get('site', {}).get('name')}'")

if __name__ == "__main__":
    main()
