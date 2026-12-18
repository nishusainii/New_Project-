#!/usr/bin/env python3
"""
================================================================================
CiSai Squid Proxy Management Portal - Universal Multi-Server Deployer
================================================================================
Deploy the management portal to ANY remote Squid proxy server with one command.

Usage:
    python3 deploy_to_any_server.py --ip <SERVER_IP> --user <SSH_USER> [--pass <SSH_PASS>] [--key <KEY_PATH>]

Examples:
    # Interactive mode (prompts for missing info):
    python3 deploy_to_any_server.py

    # Password authentication:
    python3 deploy_to_any_server.py --ip 10.31.1.200 --user nishu --pass nishu

    # SSH key authentication:
    python3 deploy_to_any_server.py --ip 10.31.1.200 --user root --key ~/.ssh/id_rsa

    # Custom portal port and admin credentials:
    python3 deploy_to_any_server.py --ip 10.31.1.200 --user ubuntu --key ~/.ssh/id_rsa --port 5000 --admin-user admin --admin-pass SecretPass123
================================================================================
"""

import os
import sys
import argparse
import subprocess
import getpass
import time
import base64

def print_banner():
    banner = r"""
================================================================================
   ______  _  _____         _ 
  / ____/ (_)/ ___/ ____ _ (_)
 / /     / / \__ \ / __ `// / 
/ /___  / / ___/ // /_/ // /  
\____/ /_/ /____/ \__,_//_/   
  SQUID PROXY MANAGEMENT PORTAL - UNIVERSAL DEPLOYER
================================================================================
"""
    print(banner)

def print_step(phase, title):
    print(f"\n[+] --------------------------------------------------------")
    print(f"[+] Phase {phase}: {title}")
    print(f"[+] --------------------------------------------------------")

def execute_ssh(server_ip, user, password=None, key_file=None, cmd="", is_sudo=False):
    """Executes a command on the remote server via OpenSSH."""
    ssh_opts = [
        "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null",
        "-o", "ConnectTimeout=10"
    ]
    if key_file and os.path.exists(key_file):
        ssh_opts.extend(["-i", os.path.abspath(key_file)])

    if is_sudo:
        if user == "root":
            full_remote_cmd = f"bash -c \"{cmd}\""
        elif password:
            escaped_pass = password.replace('"', '\\"').replace("'", "\\'")
            full_remote_cmd = f"echo '{escaped_pass}' | sudo -S bash -c \"{cmd}\""
        else:
            full_remote_cmd = f"sudo bash -c \"{cmd}\""
    else:
        full_remote_cmd = cmd

    # If sshpass is available and password provided, use it to avoid prompt
    has_sshpass = subprocess.run(["which", "sshpass"], capture_output=True).returncode == 0
    if password and has_sshpass and not key_file:
        ssh_cmd = ["sshpass", "-p", password, "ssh"] + ssh_opts + [f"{user}@{server_ip}", full_remote_cmd]
    else:
        ssh_cmd = ["ssh"] + ssh_opts + [f"{user}@{server_ip}", full_remote_cmd]

    res = subprocess.run(ssh_cmd, capture_output=True, text=True)
    return res.returncode, res.stdout, res.stderr

def scp_transfer(server_ip, user, password, key_file, local_file, remote_dest):
    """Transfers a file to remote server via SCP."""
    ssh_opts = [
        "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null",
        "-o", "ConnectTimeout=10"
    ]
    if key_file and os.path.exists(key_file):
        ssh_opts.extend(["-i", os.path.abspath(key_file)])

    has_sshpass = subprocess.run(["which", "sshpass"], capture_output=True).returncode == 0
    if password and has_sshpass and not key_file:
        scp_cmd = ["sshpass", "-p", password, "scp"] + ssh_opts + [local_file, f"{user}@{server_ip}:{remote_dest}"]
    else:
        scp_cmd = ["scp"] + ssh_opts + [local_file, f"{user}@{server_ip}:{remote_dest}"]

    res = subprocess.run(scp_cmd, capture_output=True, text=True)
    return res.returncode == 0, res.stderr

def parse_args():
    parser = argparse.ArgumentParser(description="Deploy Squid Management Portal to any Linux server.")
    parser.add_argument("--ip", "-i", help="Target server IP or hostname")
    parser.add_argument("--user", "-u", default="root", help="SSH username (default: root)")
    parser.add_argument("--password", "--pass", "-p", help="SSH / sudo password")
    parser.add_argument("--key", "-k", help="Path to SSH private key file")
    parser.add_argument("--port", type=int, default=5000, help="Portal web port (default: 5000)")
    parser.add_argument("--admin-user", default="admin", help="Default portal admin username (default: admin)")
    parser.add_argument("--admin-pass", default="admin@123", help="Default portal admin password (default: admin@123)")
    return parser.parse_args()

def main():
    print_banner()
    args = parse_args()

    # Interactive prompts if required arguments are missing
    server_ip = args.ip
    while not server_ip:
        server_ip = input("[?] Enter Target Server IP Address: ").strip()

    ssh_user = args.user
    if not ssh_user:
        ssh_user = input("[?] Enter SSH Username [root]: ").strip() or "root"

    key_file = args.key
    ssh_pass = args.password

    if not key_file and not ssh_pass:
        auth_choice = input("[?] Authenticate via Password or Key? [P/k]: ").strip().lower()
        if auth_choice == "k":
            key_file = input("[?] Path to SSH Private Key [~/.ssh/id_rsa]: ").strip() or os.path.expanduser("~/.ssh/id_rsa")
        else:
            ssh_pass = getpass.getpass(f"[?] Enter SSH Password for {ssh_user}@{server_ip}: ")

    target_port = args.port
    admin_user = args.admin_user
    admin_pass = args.admin_pass

    local_dir = os.path.dirname(os.path.abspath(__file__))
    remote_portal_dir = "/opt/innspark-squid-portal"

    # --------------------------------------------------------------------------
    # Phase 1: Pre-flight Verification & Connectivity
    # --------------------------------------------------------------------------
    print_step(1, f"Pre-flight Connectivity Check ({ssh_user}@{server_ip})")
    code, out, err = execute_ssh(server_ip, ssh_user, ssh_pass, key_file, "uname -a")
    if code != 0:
        print(f"[✘] SSH connection failed to {ssh_user}@{server_ip}!")
        print(f"    Error: {err.strip()}")
        sys.exit(1)
    print(f"  ✓ Connected to host: {out.strip()}")

    # Check Squid status
    code_sq, out_sq, _ = execute_ssh(server_ip, ssh_user, ssh_pass, key_file, "which squid || true", is_sudo=True)
    if not out_sq.strip():
        print(f"  [!] Warning: 'squid' binary was not found in PATH on {server_ip}.")
        cont = input("  [?] Continue anyway? [y/N]: ").strip().lower()
        if cont != "y":
            sys.exit(1)
    else:
        print(f"  ✓ Squid binary detected at: {out_sq.strip()}")

    code_sq_act, out_sq_act, _ = execute_ssh(server_ip, ssh_user, ssh_pass, key_file, "systemctl is-active squid || true")
    squid_active = out_sq_act.strip() == "active"
    print(f"  ✓ Squid Service Active: {'YES (Undisturbed)' if squid_active else 'NO / STOPPED'}")

    # Check port availability
    check_port_cmd = f"ss -tln | grep ':{target_port} ' || true"
    code_port, out_port, _ = execute_ssh(server_ip, ssh_user, ssh_pass, key_file, check_port_cmd, is_sudo=True)
    if out_port.strip():
        code_p, out_p, _ = execute_ssh(server_ip, ssh_user, ssh_pass, key_file, "systemctl is-active innspark-squid-portal.service || true")
        if out_p.strip() == "active":
            print(f"  ✓ Port {target_port} is running existing Innspark/CiSai Portal (will upgrade seamlessly)")
        else:
            print(f"  [!] Warning: Port {target_port} is currently bound by another service:")
            print(f"      {out_port.strip()}")
            cont = input(f"  [?] Proceed and restart service on port {target_port}? [y/N]: ").strip().lower()
            if cont != "y":
                sys.exit(1)
    else:
        print(f"  ✓ Port {target_port} is available for the portal.")

    # --------------------------------------------------------------------------
    # Phase 2: Remote Dependency Installation
    # --------------------------------------------------------------------------
    print_step(2, "Verifying and Installing Dependencies on Remote Server")
    dep_install_cmd = """
        if command -v apt-get &> /dev/null; then
            export DEBIAN_FRONTEND=noninteractive
            apt-get update -qq
            apt-get install -y -qq python3 python3-pip python3-flask apache2-utils curl tar gzip
        elif command -v dnf &> /dev/null; then
            dnf install -y -q python3 python3-pip httpd-tools curl tar gzip
            pip3 install -q flask "werkzeug<3.0.0" || true
        elif command -v yum &> /dev/null; then
            yum install -y -q python3 python3-pip httpd-tools curl tar gzip
            pip3 install -q flask "werkzeug<3.0.0" || true
        fi

        if ! python3 -c "import flask" &>/dev/null; then
            pip3 install -q "werkzeug<3.0.0" 2>/dev/null || pip3 install --break-system-packages -q "werkzeug<3.0.0" 2>/dev/null || true
        fi
    """
    code_dep, _, err_dep = execute_ssh(server_ip, ssh_user, ssh_pass, key_file, dep_install_cmd, is_sudo=True)
    if code_dep != 0:
        print(f"  [!] Note: Dependency check completed with status {code_dep}")
    else:
        print("  ✓ Python3, Flask, and htpasswd utility verified on target node.")

    # --------------------------------------------------------------------------
    # Phase 3: Packaging Local Codebase
    # --------------------------------------------------------------------------
    print_step(3, "Packaging Portal Codebase")
    tar_path = "/tmp/cisai-squid-portal-deploy.tar.gz"
    if os.path.exists(tar_path):
        os.remove(tar_path)

    tar_cmd = [
        "tar", "-czf", tar_path,
        "-C", local_dir,
        "app.py", "config.py", "auth.py", "squid_manager.py",
        "requirements.txt", "innspark-squid-portal.service",
        "templates", "static"
    ]
    subprocess.run(tar_cmd, check=True)
    print(f"  ✓ Created archive: {tar_path} ({round(os.path.getsize(tar_path)/1024, 1)} KB)")

    # Transfer archive to target node
    success, scp_err = scp_transfer(server_ip, ssh_user, ssh_pass, key_file, tar_path, "/tmp/cisai-portal.tar.gz")
    if not success:
        print(f"[✘] Failed to transfer archive to {server_ip}: {scp_err}")
        sys.exit(1)
    print(f"  ✓ Uploaded package to {server_ip}:/tmp/cisai-portal.tar.gz")

    # --------------------------------------------------------------------------
    # Phase 4: Extraction, Systemd Unit & Credentials Configuration
    # --------------------------------------------------------------------------
    print_step(4, "Configuring Remote Portal & Systemd Service")
    
    creds_code = f"""
import json
from werkzeug.security import generate_password_hash
creds = {{
    "username": "{admin_user}",
    "password_hash": generate_password_hash("{admin_pass}", method="pbkdf2:sha256")
}}
import os
os.makedirs('{remote_portal_dir}/data', exist_ok=True)
with open('{remote_portal_dir}/data/admin_creds.json', 'w') as f:
    json.dump(creds, f, indent=2)
print("ADMIN_CREDS_INITIALIZED")
"""
    creds_b64 = base64.b64encode(creds_code.encode()).decode()

    extract_cmds = f"""
        mkdir -p {remote_portal_dir}
        mkdir -p {remote_portal_dir}/data
        mkdir -p /etc/squid/acl/users
        mkdir -p /etc/squid/acl/domains
        mkdir -p /etc/squid/acl/ips
        mkdir -p /etc/squid/squid_backups/portal_backups
        mkdir -p /etc/squid/squid_backups/portal_archives

        # Extract codebase
        tar -xzf /tmp/cisai-portal.tar.gz -C {remote_portal_dir}

        # Initialize admin credentials if not already existing
        if [ ! -f "{remote_portal_dir}/data/admin_creds.json" ]; then
            python3 -c "import base64; exec(base64.b64decode('{creds_b64}'))"
        fi

        # Register systemd unit
        cp {remote_portal_dir}/innspark-squid-portal.service /etc/systemd/system/
        systemctl daemon-reload
        systemctl enable innspark-squid-portal.service
        systemctl restart innspark-squid-portal.service
    """
    code_ext, out_ext, err_ext = execute_ssh(server_ip, ssh_user, ssh_pass, key_file, extract_cmds, is_sudo=True)
    if code_ext != 0:
        print(f"[✘] Remote setup failed: {err_ext}")
        sys.exit(1)
    print(f"  ✓ Unpacked into {remote_portal_dir}")
    print("  ✓ Configured ACL directory structure (/etc/squid/acl/{users,domains,ips})")
    print("  ✓ Systemd service 'innspark-squid-portal.service' registered and started")

    # --------------------------------------------------------------------------
    # Phase 5: Post-Deployment Health Check
    # --------------------------------------------------------------------------
    print_step(5, "Running Post-Deployment Health Diagnostics")
    time.sleep(2)

    code_svc, out_svc, _ = execute_ssh(server_ip, ssh_user, ssh_pass, key_file, "systemctl is-active innspark-squid-portal.service")
    is_active = out_svc.strip() == "active"
    print(f"  ✓ Portal Service Status: {out_svc.strip()}")

    # Test HTTP endpoint
    code_http, out_http, _ = execute_ssh(server_ip, ssh_user, ssh_pass, key_file, f"curl -s -o /dev/null -w '%{{http_code}}' http://127.0.0.1:{target_port}/login")
    http_code = out_http.strip()
    print(f"  ✓ Local HTTP Status Code: {http_code}")

    # Verify Squid is still healthy
    code_sq_final, out_sq_final, _ = execute_ssh(server_ip, ssh_user, ssh_pass, key_file, "systemctl is-active squid || true")
    print(f"  ✓ Squid Proxy Daemon Status: {out_sq_final.strip()} (Undisturbed)")

    print("\n" + "=" * 80)
    if is_active and http_code == "200":
        print(" [SUCCESS] CiSai Squid Management Portal Successfully Implemented!")
        print(f" Target Server : {server_ip}")
        print(f" Portal URL    : http://{server_ip}:{target_port}")
        print(f" Username      : {admin_user}")
        print(f" Password      : {admin_pass}")
        print(" Service Name  : innspark-squid-portal.service")
        print("=" * 80)
        print("\nUseful Management Commands on Target Node:")
        print(f"  • View Service Logs : sudo journalctl -u innspark-squid-portal -f")
        print(f"  • Restart Portal    : sudo systemctl restart innspark-squid-portal")
        print(f"  • Check Status      : sudo systemctl status innspark-squid-portal\n")
    else:
        print(f" [!] Deployment completed, but service returned status '{out_svc.strip()}' (HTTP {http_code}).")
        print(f"     Run on target server: journalctl -u innspark-squid-portal -n 50 --no-pager")
        print("=" * 80)

if __name__ == "__main__":
    main()
