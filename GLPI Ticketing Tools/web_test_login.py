import re
import getpass
import requests

GLPI_BASE_URL = "https://10.31.5.171"
USERNAME = "nishusaini@am.amrita.edu"

def test_web_login():
    session = requests.Session()
    session.verify = False

    print("=" * 60)
    print("GLPI Web Portal Login Test (No API Required)")
    print(f"Target URL: {GLPI_BASE_URL}")
    print(f"Username  : {USERNAME}")
    print("=" * 60)

    password = getpass.getpass(f"Enter GLPI password for {USERNAME}: ")
    if not password:
        print("[-] Password cannot be empty.")
        return

    login_page_url = f"{GLPI_BASE_URL}/"
    login_post_url = f"{GLPI_BASE_URL}/front/login.php"
    print(f"\n[*] Fetching login page: {login_page_url} ...")
    
    try:
        r_get = session.get(login_page_url, timeout=10)
    except Exception as e:
        print(f"[-] Failed to reach GLPI: {e}")
        return

    # Extract CSRF token
    csrf_match = re.search(r'name=["\']_glpi_csrf_token["\']\s+value=["\']([^"\']+)["\']', r_get.text)
    if not csrf_match:
        csrf_match = re.search(r'property=["\']glpi:csrf_token["\']\s+content=["\']([^"\']+)["\']', r_get.text)

    if not csrf_match:
        print("[-] Could not find CSRF token on login page.")
        return
    csrf_token = csrf_match.group(1)

    # GLPI uses dynamic obfuscated field names for id="login_name" and id="login_password"
    user_field_match = re.search(r'id=["\']login_name["\']\s+name=["\']([^"\']+)["\']', r_get.text)
    if not user_field_match:
        user_field_match = re.search(r'name=["\']([^"\']+)["\']\s+[^>]*id=["\']login_name["\']', r_get.text)

    pass_field_match = re.search(r'id=["\']login_password["\']\s+name=["\']([^"\']+)["\']', r_get.text)
    if not pass_field_match:
        pass_field_match = re.search(r'name=["\']([^"\']+)["\']\s+[^>]*id=["\']login_password["\']', r_get.text)

    user_field_name = user_field_match.group(1) if user_field_match else "login_name"
    pass_field_name = pass_field_match.group(1) if pass_field_match else "login_password"

    print(f"[*] Found CSRF token and login field tokens. Submitting credentials...")

    payload = {
        "_glpi_csrf_token": csrf_token,
        user_field_name: USERNAME,
        pass_field_name: password,
        "noAUTO": "0",
        "redirect": "",
        "submit": ""
    }

    r_post = session.post(login_post_url, data=payload, timeout=10, allow_redirects=True)

    # Check if login succeeded (401 error pages contain /front/logout.php?noAUTO=1)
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
        print("\n" + "=" * 60)
        print("[+] SUCCESS! Successfully authenticated to GLPI Web Session!")
        print(f"[+] Current Page: {r_post.url}")
        print("=" * 60)
        return session
    else:
        # Check for error messages
        print(f"\n[-] Login failed (HTTP {r_post.status_code}). Check your password.")
        err_match = re.search(r'<div class=["\']alert alert-(?:danger|warning)[^>]*>(.*?)</div>\s*</div>\s*</div>', r_post.text, re.DOTALL)
        if not err_match:
            err_match = re.search(r'<div class=["\']alert alert-(?:danger|warning)[^>]*>(.*?)</div>', r_post.text, re.DOTALL)
        if err_match:
            clean_err = re.sub(r'<a\b[^>]*>.*?</a>', '', err_match.group(1), flags=re.DOTALL)
            clean_err = re.sub(r'<[^>]+>', ' ', clean_err)
            clean_err = re.sub(r'\s+', ' ', clean_err).strip()
            print(f"Server message: {clean_err}")
        return None

if __name__ == "__main__":
    requests.packages.urllib3.disable_warnings()
    test_web_login()
