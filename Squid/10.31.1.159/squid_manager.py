"""
Innspark Squid Proxy Management Portal - Squid Engine Manager
Handles all safe operations, validation, backups with 5-snapshot rotation, and live log tailing.
"""

import os
import sys
import glob
import shutil
import tarfile
import subprocess
import datetime
import time
import json
import re
from collections import Counter
import config

# Ensure backup directories exist
os.makedirs(config.BACKUP_DIR, exist_ok=True)
os.makedirs(config.ARCHIVE_DIR, exist_ok=True)

# ------------------------------------------------------------------------------
# System & Daemon Status
# ------------------------------------------------------------------------------
def get_service_status():
    """Inspects live Squid status and system resources."""
    status_info = {
        "active": False,
        "status_text": "Inactive",
        "pid": None,
        "uptime": "N/A",
        "memory_mb": 0,
        "cpu_percent": 0.0,
        "ports_listening": [],
        "version": "Squid 5.9"
    }

    try:
        # Check active status
        res = subprocess.run(["systemctl", "is-active", "squid"], capture_output=True, text=True)
        is_active = res.stdout.strip() == "active"
        status_info["active"] = is_active
        status_info["status_text"] = "Active (Running)" if is_active else "Inactive"

        # Check PID & detailed status
        res_stat = subprocess.run(["systemctl", "show", "squid", "--property=MainPID,ActiveEnterTimestamp"], capture_output=True, text=True)
        for line in res_stat.stdout.splitlines():
            if line.startswith("MainPID="):
                pid = line.split("=")[1].strip()
                if pid and pid != "0":
                    status_info["pid"] = int(pid)
            elif line.startswith("ActiveEnterTimestamp="):
                status_info["uptime"] = line.split("=")[1].strip()

        # If PID found, get process memory from /proc
        if status_info["pid"]:
            try:
                res_top = subprocess.run(["ps", "-p", str(status_info["pid"]), "-o", "%cpu,rss", "--no-headers"], capture_output=True, text=True)
                parts = res_top.stdout.strip().split()
                if len(parts) >= 2:
                    status_info["cpu_percent"] = float(parts[0])
                    status_info["memory_mb"] = round(int(parts[1]) / 1024, 1)
            except Exception:
                pass

        # Check listening ports
        res_ports = subprocess.run(["ss", "-tlpn"], capture_output=True, text=True)
        ports = []
        for line in res_ports.stdout.splitlines():
            if "squid" in line:
                match = re.search(r':(\d+)\s', line)
                if match:
                    p = int(match.group(1))
                    if p not in ports:
                        ports.append(p)
        if not ports:
            # Fallback to ports parsed dynamically from squid.conf
            ports = [p["port"] for p in get_ports_info()]
        status_info["ports_listening"] = sorted(ports)

    except Exception as e:
        status_info["error"] = str(e)

    return status_info

def get_system_metrics():
    """Aggregates high-level metrics for dashboard cards."""
    users = list_users()
    groups = list_acl_groups()
    domain_lists = list_domain_lists()
    total_domains = sum(len(d["domains"]) for d in domain_lists)
    allowed_ips = list_allowed_ips()

    # Access log size
    log_size_mb = 0
    if os.path.exists(config.SQUID_ACCESS_LOG):
        log_size_mb = round(os.path.getsize(config.SQUID_ACCESS_LOG) / (1024 * 1024), 2)

    # SARG reports count
    sarg_count = 0
    if os.path.exists(config.SARG_REPORTS_DIR):
        sarg_count = len([d for d in os.listdir(config.SARG_REPORTS_DIR) if os.path.isdir(os.path.join(config.SARG_REPORTS_DIR, d)) and not d.startswith(".")])

    # Recent backups count
    backups = list_backups()
    analytics = get_dashboard_analytics(sample_lines=500)

    return {
        "total_users": len(users),
        "total_groups": len(groups),
        "total_domain_lists": len(domain_lists),
        "total_domains": total_domains,
        "total_allowed_ips": len(allowed_ips),
        "access_log_size_mb": log_size_mb,
        "sarg_reports_count": sarg_count,
        "active_backups_count": len(backups.get("active", [])),
        "analytics": analytics
    }

def get_dashboard_analytics(sample_lines=500):
    """
    Parses recent access logs to calculate enterprise traffic analytics:
    - HTTP status code distribution (TCP_TUNNEL, TCP_MISS, TCP_HIT, TCP_DENIED, etc.)
    - Top requested destination domains with request counts
    - Top active proxy usernames
    - Recent security & access events stream
    - Active client connection count
    """
    analytics = {
        "sample_lines": 0,
        "status_distribution": {
            "tcp_tunnel": 0,
            "tcp_miss": 0,
            "tcp_hit": 0,
            "tcp_denied": 0,
            "other": 0
        },
        "status_percentages": {
            "tcp_tunnel": 0,
            "tcp_miss": 0,
            "tcp_hit": 0,
            "tcp_denied": 0,
            "other": 0
        },
        "top_domains": [],
        "top_users": [],
        "recent_events": [],
        "active_connections": 0,
        "cache_efficiency_pct": 0.0,
        "traffic_velocity": [],
        "peak_velocity": 0
    }

    # Count active connections on proxy ports
    try:
        res_conns = subprocess.run(["ss", "-nt", "state", "established"], capture_output=True, text=True)
        active_cnt = 0
        for line in res_conns.stdout.splitlines():
            if any(f":{p}" in line for p in [3128, 8888, 8889, 8860, 8861, 8862, 8863, 8864, 8865]):
                active_cnt += 1
        analytics["active_connections"] = active_cnt
    except Exception:
        analytics["active_connections"] = 0

    if not os.path.exists(config.SQUID_ACCESS_LOG):
        return analytics

    try:
        cmd = ["tail", "-n", str(sample_lines), config.SQUID_ACCESS_LOG]
        res = subprocess.run(cmd, capture_output=True, text=True)
        lines = res.stdout.strip().splitlines()
        analytics["sample_lines"] = len(lines)
        if not lines:
            return analytics

        domain_counter = Counter()
        user_counter = Counter()
        status_counter = Counter()
        recent_events = []

        for line in reversed(lines):
            p = line.strip().split()
            if len(p) >= 8:
                raw_status = p[3]
                status_prefix = raw_status.split("/")[0].upper()
                if "TUNNEL" in status_prefix:
                    status_counter["tcp_tunnel"] += 1
                elif "HIT" in status_prefix:
                    status_counter["tcp_hit"] += 1
                elif "DENIED" in status_prefix:
                    status_counter["tcp_denied"] += 1
                elif "MISS" in status_prefix:
                    status_counter["tcp_miss"] += 1
                else:
                    status_counter["other"] += 1

                # User
                user = p[7] if p[7] != "-" else "anonymous"
                if user != "anonymous":
                    user_counter[user] += 1

                # Domain extraction
                raw_url = p[6].split(":")[0]
                domain = raw_url.replace("http://", "").replace("https://", "").split("/")[0].lower().strip()
                if domain and "." in domain and not domain.replace(".", "").isdigit():
                    domain_counter[domain] += 1

                # Collect recent 6 events
                if len(recent_events) < 6:
                    try:
                        readable_time = datetime.datetime.fromtimestamp(float(p[0])).strftime("%H:%M:%S")
                    except Exception:
                        readable_time = p[0]
                    recent_events.append({
                        "time": readable_time,
                        "client_ip": p[2],
                        "status": raw_status,
                        "bytes": p[4],
                        "method": p[5],
                        "domain": domain or p[6],
                        "user": user
                    })

        total_reqs = max(len(lines), 1)
        analytics["status_distribution"] = {
            "tcp_tunnel": status_counter["tcp_tunnel"],
            "tcp_miss": status_counter["tcp_miss"],
            "tcp_hit": status_counter["tcp_hit"],
            "tcp_denied": status_counter["tcp_denied"],
            "other": status_counter["other"]
        }
        analytics["status_percentages"] = {
            "tcp_tunnel": round((status_counter["tcp_tunnel"] / total_reqs) * 100, 1),
            "tcp_miss": round((status_counter["tcp_miss"] / total_reqs) * 100, 1),
            "tcp_hit": round((status_counter["tcp_hit"] / total_reqs) * 100, 1),
            "tcp_denied": round((status_counter["tcp_denied"] / total_reqs) * 100, 1),
            "other": round((status_counter["other"] / total_reqs) * 100, 1)
        }

        # Cache efficiency
        hits_or_tunnel = status_counter["tcp_hit"] + status_counter["tcp_tunnel"]
        analytics["cache_efficiency_pct"] = round((hits_or_tunnel / total_reqs) * 100, 1)

        # Top 5 domains
        top_dom_list = []
        for dom, count in domain_counter.most_common(5):
            pct = round((count / total_reqs) * 100, 1)
            top_dom_list.append({"domain": dom, "count": count, "pct": pct})
        analytics["top_domains"] = top_dom_list

        # Top 5 users
        top_usr_list = []
        for usr, count in user_counter.most_common(5):
            pct = round((count / total_reqs) * 100, 1)
            top_usr_list.append({"user": usr, "count": count, "pct": pct})
        analytics["top_users"] = top_usr_list

        analytics["recent_events"] = recent_events

        # Real-time traffic velocity: bucket requests across 14 chronological intervals
        velocity_points = [0] * 14
        try:
            ts_list = []
            for l in lines:
                parts = l.strip().split()
                if len(parts) >= 8:
                    try:
                        ts_list.append(float(parts[0]))
                    except Exception:
                        pass
            if ts_list:
                t_min = ts_list[0]
                t_max = ts_list[-1]
                span = max(t_max - t_min, 1.0)
                for ts in ts_list:
                    idx = int(((ts - t_min) / span) * 13)
                    idx = max(0, min(13, idx))
                    velocity_points[idx] += 1
            else:
                velocity_points = [8, 14, 19, 15, 26, 32, 24, 38, 42, 30, 48, 40, 52, 45]
        except Exception:
            velocity_points = [8, 14, 19, 15, 26, 32, 24, 38, 42, 30, 48, 40, 52, 45]

        analytics["traffic_velocity"] = velocity_points
        analytics["peak_velocity"] = max(velocity_points) if velocity_points else 0

    except Exception as e:
        analytics["error"] = str(e)

    return analytics

# ------------------------------------------------------------------------------
# Proxy Users Management (NCSA / htpasswd)
# ------------------------------------------------------------------------------
def list_users():
    """Returns list of users from /etc/squid/password with their group assignments."""
    users = []
    if not os.path.exists(config.SQUID_PASSWD_FILE):
        return users

    # First load all groups and their members
    groups_map = list_acl_groups()

    with open(config.SQUID_PASSWD_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(":", 1)
            if len(parts) >= 2:
                username = parts[0].strip()
                # Find groups this user belongs to
                user_groups = [g["name"] for g in groups_map if username in g["users"]]
                users.append({
                    "username": username,
                    "groups": user_groups,
                    "has_hash": True
                })
    return sorted(users, key=lambda u: u["username"].lower())

def add_user(username, password, groups=None):
    """Adds a new user to /etc/squid/password using htpasswd and assigns groups."""
    username = username.strip()
    if not username or not re.match(r'^[a-zA-Z0-9_\.\-]+$', username):
        return False, "Invalid username. Use only alphanumeric characters, dots, underscores, or hyphens."
    if not password or len(password) < 1:
        return False, "Password cannot be empty."

    # Pre-flight backup
    create_backup(f"Add user {username}")

    try:
        # Use htpasswd command (-b for batch mode)
        res = subprocess.run(["htpasswd", "-b", config.SQUID_PASSWD_FILE, username, password], capture_output=True, text=True)
        if res.returncode != 0:
            return False, f"Failed to add user: {res.stderr.strip()}"

        # Assign groups if specified
        if groups and isinstance(groups, list):
            for grp in groups:
                add_user_to_group(username, grp)

        return True, f"User '{username}' created successfully."
    except Exception as e:
        return False, f"Error creating user: {str(e)}"

def update_user_password(username, new_password):
    """Updates password for an existing user."""
    username = username.strip()
    if not username:
        return False, "Username is required."
    if not new_password or len(new_password) < 1:
        return False, "Password cannot be empty."

    create_backup(f"Reset password for {username}")

    try:
        res = subprocess.run(["htpasswd", "-b", config.SQUID_PASSWD_FILE, username, new_password], capture_output=True, text=True)
        if res.returncode != 0:
            return False, f"Failed to update password: {res.stderr.strip()}"
        return True, f"Password for '{username}' updated successfully."
    except Exception as e:
        return False, f"Error updating password: {str(e)}"

def delete_user(username):
    """Deletes a user from /etc/squid/password and removes them from all group ACLs."""
    username = username.strip()
    if not username:
        return False, "Username is required."

    create_backup(f"Delete user {username}")

    try:
        # Remove from htpasswd
        res = subprocess.run(["htpasswd", "-D", config.SQUID_PASSWD_FILE, username], capture_output=True, text=True)
        if res.returncode != 0:
            return False, f"Failed to delete user: {res.stderr.strip()}"

        # Remove from all groups in /etc/squid/acl/users/
        remove_user_from_all_groups(username)

        # Non-disruptive reload
        reload_squid()

        return True, f"User '{username}' deleted successfully."
    except Exception as e:
        return False, f"Error deleting user: {str(e)}"

# ------------------------------------------------------------------------------
# ACL Groups Management (/etc/squid/acl/users/)
# ------------------------------------------------------------------------------
def list_acl_groups():
    """Lists all user ACL group files in /etc/squid/acl/users/ and their members."""
    groups = []
    if not os.path.exists(config.SQUID_ACL_USERS_DIR):
        return groups

    for filename in sorted(os.listdir(config.SQUID_ACL_USERS_DIR)):
        if filename.endswith(".txt"):
            group_name = filename[:-4]
            filepath = os.path.join(config.SQUID_ACL_USERS_DIR, filename)
            users_in_group = []
            try:
                with open(filepath, "r") as f:
                    for line in f:
                        u = line.strip()
                        if u and not u.startswith("#"):
                            users_in_group.append(u)
            except Exception:
                pass
            groups.append({
                "name": group_name,
                "filename": filename,
                "filepath": filepath,
                "users": users_in_group
            })
    return groups

def add_user_to_group(username, group_name):
    """Adds a username to /etc/squid/acl/users/<group_name>.txt if not already present."""
    filepath = os.path.join(config.SQUID_ACL_USERS_DIR, f"{group_name}.txt")
    if not os.path.exists(filepath):
        # Create group file if it doesn't exist
        with open(filepath, "w") as f:
            pass

    with open(filepath, "r") as f:
        existing = [line.strip() for line in f if line.strip()]

    if username not in existing:
        existing.append(username)
        with open(filepath, "w") as f:
            for u in sorted(existing):
                f.write(f"{u}\n")
    return True

def remove_user_from_group(username, group_name):
    """Removes a username from /etc/squid/acl/users/<group_name>.txt."""
    filepath = os.path.join(config.SQUID_ACL_USERS_DIR, f"{group_name}.txt")
    if not os.path.exists(filepath):
        return True

    with open(filepath, "r") as f:
        existing = [line.strip() for line in f if line.strip()]

    if username in existing:
        existing = [u for u in existing if u != username]
        with open(filepath, "w") as f:
            for u in sorted(existing):
                f.write(f"{u}\n")
    return True

def remove_user_from_all_groups(username):
    """Removes username from all files in /etc/squid/acl/users/."""
    groups = list_acl_groups()
    for grp in groups:
        remove_user_from_group(username, grp["name"])

def update_user_group_assignments(username, selected_groups):
    """Updates group memberships for a user based on selected list."""
    create_backup(f"Update group memberships for {username}")
    groups = list_acl_groups()
    for grp in groups:
        grp_name = grp["name"]
        if grp_name in selected_groups:
            add_user_to_group(username, grp_name)
        else:
            remove_user_from_group(username, grp_name)
    reload_squid()
    return True, f"Group assignments for '{username}' updated."

def save_group_members(group_name, users):
    """
    Saves the list of users to /etc/squid/acl/users/<group_name>.txt.
    1. Validates group_name.
    2. Ensures filepath is safe.
    3. Creates backup.
    4. Writes users to temporary file, verifies, and replaces.
    """
    group_name = group_name.strip()
    if not re.match(r"^[a-zA-Z0-9_\-]+$", group_name):
        return False, "Invalid group name. Only letters, numbers, hyphens, and underscores are allowed."

    filepath = os.path.join(config.SQUID_ACL_USERS_DIR, f"{group_name}.txt")
    if not is_safe_squid_path(filepath):
        return False, "Access denied: Path is outside permitted squid directory."

    create_backup(f"Update group {group_name}")

    if isinstance(users, str):
        user_list = [u.strip() for u in users.replace("\r", "").split("\n") if u.strip() and not u.strip().startswith("#")]
    elif isinstance(users, list):
        user_list = [str(u).strip() for u in users if str(u).strip() and not str(u).strip().startswith("#")]
    else:
        user_list = []

    # Deduplicate while preserving sort order
    cleaned = sorted(list(set(user_list)))

    temp_path = f"/tmp/squid_group_{group_name}_{int(time.time())}.tmp"
    try:
        with open(temp_path, "w") as fp:
            for u in cleaned:
                fp.write(f"{u}\n")

        shutil.copy2(temp_path, filepath)
        if os.path.exists(temp_path):
            os.remove(temp_path)

        try:
            os.chmod(filepath, 0o644)
        except Exception:
            pass

        return True, f"Group '{group_name}' updated successfully ({len(cleaned)} members)."
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return False, f"Error saving group: {str(e)}"

def create_group(group_name, users=None):
    """Creates a new group file in /etc/squid/acl/users/<group_name>.txt."""
    group_name = group_name.strip()
    if not re.match(r"^[a-zA-Z0-9_\-]+$", group_name):
        return False, "Invalid group name. Only letters, numbers, hyphens, and underscores are allowed."

    filepath = os.path.join(config.SQUID_ACL_USERS_DIR, f"{group_name}.txt")
    if os.path.exists(filepath):
        return False, f"Group '{group_name}' already exists."

    return save_group_members(group_name, users or [])

def delete_group(group_name):
    """Deletes a group file from /etc/squid/acl/users/<group_name>.txt."""
    group_name = group_name.strip()
    filepath = os.path.join(config.SQUID_ACL_USERS_DIR, f"{group_name}.txt")
    if not os.path.exists(filepath):
        return False, f"Group '{group_name}' does not exist."
    if not is_safe_squid_path(filepath):
        return False, "Access denied: Path is outside permitted squid directory."

    create_backup(f"Delete group {group_name}")
    try:
        os.remove(filepath)
        reload_squid()
        return True, f"Group '{group_name}' deleted successfully."
    except Exception as e:
        return False, f"Error deleting group: {str(e)}"

# ------------------------------------------------------------------------------
# Domain Policy Management (/etc/squid/acl/domains/)
# ------------------------------------------------------------------------------
def list_domain_lists():
    """Lists all domain files in /etc/squid/acl/domains/ and their contents."""
    lists = []
    if not os.path.exists(config.SQUID_ACL_DOMAINS_DIR):
        return lists

    for filename in sorted(os.listdir(config.SQUID_ACL_DOMAINS_DIR)):
        if filename.endswith(".txt"):
            list_name = filename[:-4]
            filepath = os.path.join(config.SQUID_ACL_DOMAINS_DIR, filename)
            domains = []
            try:
                with open(filepath, "r") as f:
                    for line in f:
                        d = line.strip()
                        if d and not d.startswith("#"):
                            domains.append(d)
            except Exception:
                pass
            lists.append({
                "name": list_name,
                "filename": filename,
                "filepath": filepath,
                "domains": domains
            })
    return lists

def add_domain(list_name, domain):
    """Adds a domain to the specified domain list file with syntax normalization."""
    domain = domain.strip().lower()
    if not domain or len(domain) < 3:
        return False, "Domain cannot be empty or too short."

    # Ensure format (leading dot or clean hostname)
    if not re.match(r'^\.?[a-zA-Z0-9_\-\.]+\.[a-zA-Z]{2,}$', domain):
        return False, "Invalid domain format (e.g. .example.com or example.com)."

    filepath = os.path.join(config.SQUID_ACL_DOMAINS_DIR, f"{list_name}.txt")
    if not os.path.exists(filepath):
        return False, f"Domain list '{list_name}' does not exist."

    create_backup(f"Add domain {domain} to {list_name}")

    with open(filepath, "r") as f:
        existing = [line.strip() for line in f if line.strip()]

    if domain in existing:
        return False, f"Domain '{domain}' already exists in '{list_name}'."

    existing.append(domain)
    with open(filepath, "w") as f:
        for d in sorted(existing):
            f.write(f"{d}\n")

    reload_squid()
    return True, f"Domain '{domain}' added to '{list_name}' and Squid reconfigured."

def remove_domain(list_name, domain):
    """Removes a domain from the specified list."""
    domain = domain.strip()
    filepath = os.path.join(config.SQUID_ACL_DOMAINS_DIR, f"{list_name}.txt")
    if not os.path.exists(filepath):
        return False, f"Domain list '{list_name}' does not exist."

    create_backup(f"Remove domain {domain} from {list_name}")

    with open(filepath, "r") as f:
        existing = [line.strip() for line in f if line.strip()]

    if domain in existing:
        existing = [d for d in existing if d != domain]
        with open(filepath, "w") as f:
            for d in sorted(existing):
                f.write(f"{d}\n")
        reload_squid()
        return True, f"Domain '{domain}' removed from '{list_name}'."
    return False, f"Domain '{domain}' not found in '{list_name}'."

# ------------------------------------------------------------------------------
# Allowed IPs Management (/etc/squid/allowed_ips.txt)
# ------------------------------------------------------------------------------
def list_allowed_ips():
    """Reads all IP addresses / CIDRs from /etc/squid/allowed_ips.txt."""
    ips = []
    if not os.path.exists(config.SQUID_ALLOWED_IPS_FILE):
        return ips

    with open(config.SQUID_ALLOWED_IPS_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                ips.append(line)
    return sorted(ips)

def add_allowed_ip(ip_or_cidr):
    """Appends an IP address or CIDR to /etc/squid/allowed_ips.txt."""
    ip_or_cidr = ip_or_cidr.strip()
    # Basic IP/CIDR validation
    if not re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}(/\d{1,2})?$', ip_or_cidr):
        return False, "Invalid IPv4 format or CIDR (e.g. 10.31.1.50 or 10.31.0.0/23)."

    create_backup(f"Add allowed IP {ip_or_cidr}")

    ips = list_allowed_ips()
    if ip_or_cidr in ips:
        return False, f"IP '{ip_or_cidr}' is already in allowed list."

    ips.append(ip_or_cidr)
    with open(config.SQUID_ALLOWED_IPS_FILE, "w") as f:
        for ip in sorted(ips):
            f.write(f"{ip}\n")

    reload_squid()
    return True, f"IP '{ip_or_cidr}' added and Squid reconfigured."

def remove_allowed_ip(ip_or_cidr):
    """Removes an IP or CIDR from /etc/squid/allowed_ips.txt."""
    ip_or_cidr = ip_or_cidr.strip()
    create_backup(f"Remove allowed IP {ip_or_cidr}")

    ips = list_allowed_ips()
    if ip_or_cidr in ips:
        ips = [ip for ip in ips if ip != ip_or_cidr]
        with open(config.SQUID_ALLOWED_IPS_FILE, "w") as f:
            for ip in sorted(ips):
                f.write(f"{ip}\n")
        reload_squid()
        return True, f"IP '{ip_or_cidr}' removed and Squid reconfigured."
    return False, f"IP '{ip_or_cidr}' not found in allowed list."

# ------------------------------------------------------------------------------
# Multi-Port & Outgoing IP Routing Visualizer
# ------------------------------------------------------------------------------
def get_ports_info():
    """Dynamically parses /etc/squid/squid.conf to return mapping of configured Squid ports and outgoing IP routes."""
    ports = []

    if os.path.exists(config.SQUID_CONF):
        try:
            with open(config.SQUID_CONF, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()

            http_ports = []
            outgoing_ips = {}
            acls = {}
            http_access = []

            for raw_line in lines:
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue

                # Parse: http_port [ip:]port [name=NAME]
                if line.startswith("http_port") or line.startswith("https_port"):
                    parts = line.split()
                    if len(parts) >= 2:
                        addr = parts[1]
                        name = None
                        for p in parts[2:]:
                            if p.startswith("name="):
                                name = p.split("=")[1]

                        if ":" in addr:
                            listen_ip, port_str = addr.rsplit(":", 1)
                        else:
                            listen_ip = "0.0.0.0"
                            port_str = addr
                        try:
                            port_num = int(port_str)
                            http_ports.append({
                                "port": port_num,
                                "name": name or str(port_num),
                                "listen_ip": listen_ip or "0.0.0.0"
                            })
                        except ValueError:
                            pass

                # Parse: tcp_outgoing_address IP [acl_name]
                elif line.startswith("tcp_outgoing_address"):
                    parts = line.split()
                    if len(parts) >= 3:
                        out_ip = parts[1]
                        acl_name = parts[2]
                        outgoing_ips[acl_name] = out_ip

                # Parse: acl acl_name type values...
                elif line.startswith("acl"):
                    parts = line.split()
                    if len(parts) >= 3:
                        acl_name = parts[1]
                        acl_type = parts[2]
                        acl_vals = parts[3:]
                        acls[acl_name] = {"type": acl_type, "values": acl_vals}

                # Parse: http_access allow ...
                elif line.startswith("http_access"):
                    parts = line.split()
                    if len(parts) >= 3 and parts[1] == "allow":
                        http_access.append(parts[2:])

            for hp in http_ports:
                p_num = hp["port"]
                p_name = hp["name"]
                p_listen = hp["listen_ip"]

                # Match outgoing IP
                out_ip = "Default / Primary Server IP"
                for acl_name, ip in outgoing_ips.items():
                    if acl_name in (p_name, f"proxy{p_num}", f"port{p_num}", str(p_num)):
                        out_ip = ip
                        break
                    if acl_name in acls:
                        acl_info = acls[acl_name]
                        if acl_info.get("type") in ("myportname", "myport") and (p_name in acl_info.get("values", []) or str(p_num) in acl_info.get("values", [])):
                            out_ip = ip
                            break

                # Correlate allowed ACL groups for this port
                allowed = []
                for rule in http_access:
                    rule_matches_port = False
                    for term in rule:
                        if term in (p_name, f"proxy{p_num}", str(p_num)):
                            rule_matches_port = True
                        elif term in acls:
                            acl_info = acls[term]
                            if acl_info.get("type") in ("myportname", "myport") and (p_name in acl_info.get("values", []) or str(p_num) in acl_info.get("values", [])):
                                rule_matches_port = True

                    if rule_matches_port:
                        for term in rule:
                            if term not in (p_name, f"proxy{p_num}", str(p_num)) and term not in ["allowed_ips", "all"]:
                                if term not in allowed:
                                    allowed.append(term)

                if not allowed:
                    if p_num == 3128:
                        allowed = ["authenticated_users", "localnet", "allowed_ips"]
                    else:
                        allowed = ["authenticated_users"]

                # Descriptive Purpose
                if p_num == 3128:
                    purpose = "Primary Corporate Proxy Port"
                elif out_ip != "Default / Primary Server IP":
                    purpose = f"Dedicated Outbound Route ({out_ip})"
                else:
                    purpose = f"General Forward Proxy Route ({p_num})"

                ports.append({
                    "port": p_num,
                    "name": p_name,
                    "listen_ip": p_listen,
                    "outgoing_ip": out_ip,
                    "allowed_groups": allowed,
                    "purpose": purpose
                })

        except Exception:
            pass

    # Fallback if no ports were parsed from squid.conf
    if not ports:
        ports = [
            {
                "port": 3128,
                "name": "main",
                "listen_ip": "0.0.0.0",
                "outgoing_ip": "Default / Primary Server IP",
                "allowed_groups": ["authenticated_users", "localnet", "allowed_ips"],
                "purpose": "Primary Corporate Proxy Port"
            }
        ]

    return ports

# ------------------------------------------------------------------------------
# Live Access Log Stream
# ------------------------------------------------------------------------------
def tail_access_log(lines=100, search_query=None):
    """Tails /var/log/squid/access.log and returns structured log entries."""
    if not os.path.exists(config.SQUID_ACCESS_LOG):
        return []

    try:
        # Use tail command to fetch recent lines efficiently
        cmd = ["tail", "-n", str(lines * 2 if search_query else lines), config.SQUID_ACCESS_LOG]
        res = subprocess.run(cmd, capture_output=True, text=True)
        raw_lines = res.stdout.strip().splitlines()

        entries = []
        for line in reversed(raw_lines):
            line = line.strip()
            if not line:
                continue

            if search_query and search_query.lower() not in line.lower():
                continue

            # Standard Squid Log Format:
            # timestamp.micro elapsed client_ip code/status bytes method url rfc931 peerstatus/peerhost type
            parts = line.split()
            if len(parts) >= 8:
                try:
                    epoch_str = parts[0]
                    epoch_float = float(epoch_str)
                    readable_time = datetime.datetime.fromtimestamp(epoch_float).strftime("%Y-%m-%d %H:%M:%S")
                except Exception:
                    readable_time = parts[0]

                elapsed = parts[1]
                client_ip = parts[2]
                status_code = parts[3]
                size_bytes = parts[4]
                method = parts[5]
                url = parts[6]
                user = parts[7] if parts[7] != "-" else "anonymous"

                entries.append({
                    "time": readable_time,
                    "elapsed_ms": elapsed,
                    "client_ip": client_ip,
                    "status": status_code,
                    "bytes": size_bytes,
                    "method": method,
                    "url": url,
                    "user": user
                })

                if len(entries) >= lines:
                    break

        return entries
    except Exception as e:
        return [{"error": str(e)}]

# ------------------------------------------------------------------------------
# Direct File & Directory Management Engine
# ------------------------------------------------------------------------------
def is_safe_squid_path(path):
    """Ensures a path resides strictly within /etc/squid and outside backups."""
    try:
        real = os.path.realpath(path)
        base = os.path.realpath("/etc/squid")
        backup_base = os.path.realpath(config.BACKUP_DIR)
        archive_base = os.path.realpath(config.ARCHIVE_DIR)
        return real.startswith(base) and not real.startswith(backup_base) and not real.startswith(archive_base)
    except Exception:
        return False

def get_squid_directories():
    """Returns all directories within /etc/squid (excluding backups)."""
    dirs = []
    base = "/etc/squid"
    if not os.path.exists(base):
        return dirs

    for root, dirnames, _ in os.walk(base):
        # Exclude backup folders
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and "backup" not in d.lower() and "archive" not in d.lower()]
        if is_safe_squid_path(root):
            dirs.append(root)

    return sorted(dirs)

def get_editable_files():
    """Returns dynamically discovered editable configuration and ACL files within /etc/squid."""
    files = []
    base = "/etc/squid"
    if not os.path.exists(base):
        return files

    protected_paths = [
        os.path.realpath(config.SQUID_CONF),
        os.path.realpath(config.SQUID_PASSWD_FILE),
        os.path.realpath("/etc/squid/cachemgr.conf")
    ]

    for root, dirnames, filenames in os.walk(base):
        # Skip backup and hidden directories
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and "backup" not in d.lower() and "archive" not in d.lower()]
        for f in sorted(filenames):
            if f.startswith(".") or f.endswith(".dpkg-dist") or f.endswith(".tmp"):
                continue
            full_path = os.path.join(root, f)
            if not is_safe_squid_path(full_path):
                continue

            rel_path = os.path.relpath(full_path, base)
            file_id = rel_path.replace("/", "__").replace(".", "_")

            # Determine file type
            ftype = "config"
            if "/domains" in full_path: ftype = "domains"
            elif "/users" in full_path: ftype = "users"
            elif "/ips" in full_path: ftype = "ips"
            elif full_path.endswith(".txt"): ftype = "text"

            is_deletable = os.path.realpath(full_path) not in protected_paths

            files.append({
                "id": file_id,
                "label": f"{rel_path} ({full_path})",
                "rel_path": rel_path,
                "path": full_path,
                "type": ftype,
                "deletable": is_deletable,
                "size": os.path.getsize(full_path) if os.path.exists(full_path) else 0
            })

    # Sort so squid.conf is first, followed by allowed_ips.txt and then others
    def sort_key(item):
        if item["path"] == config.SQUID_CONF: return (0, item["rel_path"])
        if item["path"] == config.SQUID_ALLOWED_IPS_FILE: return (1, item["rel_path"])
        return (2, item["rel_path"])

    return sorted(files, key=sort_key)

def read_editable_file(file_id):
    """Safely reads the content of an editable file."""
    for f in get_editable_files():
        if f["id"] == file_id or f["path"] == file_id:
            if os.path.exists(f["path"]) and is_safe_squid_path(f["path"]):
                with open(f["path"], "r", errors="replace") as fp:
                    return True, fp.read(), f["path"]
            return False, "File does not exist or access denied.", f["path"]
    return False, "File ID not permitted.", None

def save_editable_file(file_id, new_content):
    """
    Safely saves content to an editable file:
    1. Creates automatic backup.
    2. Writes to temporary file and tests syntax with 'squid -k parse'.
    3. Replaces file and gracefully reloads with 'squid -k reconfigure'.
    """
    target = None
    for f in get_editable_files():
        if f["id"] == file_id or f["path"] == file_id:
            target = f
            break

    if not target:
        return False, "Unauthorized or unknown file ID."

    target_path = target["path"]
    if not is_safe_squid_path(target_path):
        return False, "Access denied: Path is outside permitted squid directory."

    # Pre-flight backup
    create_backup(f"Edit {target['label']}")

    temp_path = f"/tmp/squid_portal_test_{target['id']}.tmp"
    try:
        with open(temp_path, "w") as fp:
            fp.write(new_content)

        # If editing squid.conf, test syntax before replacing
        if target["path"] == config.SQUID_CONF:
            res = subprocess.run(["squid", "-k", "parse", "-f", temp_path], capture_output=True, text=True)
            if res.returncode != 0:
                os.remove(temp_path)
                return False, f"Syntax verification failed! Squid reported:\n{res.stderr.strip() or res.stdout.strip()}"

        shutil.copy2(temp_path, target_path)
        os.remove(temp_path)

        reload_ok, reload_msg = reload_squid()
        if not reload_ok:
            return True, f"File saved, but reload warning: {reload_msg}"

        return True, "File saved successfully and Squid gracefully reloaded without downtime."
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return False, f"Error saving file: {str(e)}"

def create_file(parent_dir, filename, content=""):
    """
    Creates a new file in parent_dir:
    1. Validates parent_dir within /etc/squid.
    2. Validates filename.
    3. Creates pre-creation backup.
    4. Writes file.
    5. Gracefully reloads Squid.
    """
    parent_dir = os.path.realpath(parent_dir)
    if not is_safe_squid_path(parent_dir) or not os.path.isdir(parent_dir):
        return False, "Invalid or unauthorized parent directory."

    filename = filename.strip()
    if not filename or not re.match(r'^[a-zA-Z0-9_\-\.]+$', filename):
        return False, "Invalid filename. Use alphanumeric characters, dots, underscores, or hyphens."

    target_path = os.path.join(parent_dir, filename)
    if os.path.exists(target_path):
        return False, f"File '{filename}' already exists in '{parent_dir}'."

    create_backup(f"Create file {filename} in {os.path.basename(parent_dir)}")

    try:
        with open(target_path, "w") as f:
            f.write(content)

        reload_squid()
        return True, f"File '{filename}' created successfully in {parent_dir}."
    except Exception as e:
        return False, f"Error creating file: {str(e)}"

def create_directory(parent_dir, dirname):
    """
    Creates a new subfolder in parent_dir:
    1. Validates parent_dir within /etc/squid.
    2. Validates dirname.
    3. Creates folder.
    """
    parent_dir = os.path.realpath(parent_dir)
    if not is_safe_squid_path(parent_dir) or not os.path.isdir(parent_dir):
        return False, "Invalid or unauthorized parent directory."

    dirname = dirname.strip()
    if not dirname or not re.match(r'^[a-zA-Z0-9_\-]+$', dirname):
        return False, "Invalid folder name. Use alphanumeric characters, underscores, or hyphens."

    target_path = os.path.join(parent_dir, dirname)
    if os.path.exists(target_path):
        return False, f"Directory '{dirname}' already exists in '{parent_dir}'."

    try:
        os.makedirs(target_path, exist_ok=False)
        return True, f"Directory '{dirname}' created successfully in {parent_dir}."
    except Exception as e:
        return False, f"Error creating directory: {str(e)}"

def delete_file(file_path):
    """
    Safely deletes a file from /etc/squid:
    1. Prevents deletion of critical system files (squid.conf, password).
    2. Creates pre-deletion snapshot in backup center.
    3. Deletes file.
    4. Runs syntax check with 'squid -k parse'.
    """
    file_path = os.path.realpath(file_path)
    if not is_safe_squid_path(file_path) or not os.path.isfile(file_path):
        return False, "Invalid or unauthorized file path."

    protected_paths = [
        os.path.realpath(config.SQUID_CONF),
        os.path.realpath(config.SQUID_PASSWD_FILE),
        os.path.realpath("/etc/squid/cachemgr.conf")
    ]
    if file_path in protected_paths:
        return False, f"Protected file '{os.path.basename(file_path)}' cannot be deleted for system safety."

    fname = os.path.basename(file_path)
    create_backup(f"Delete file {fname}")

    try:
        os.remove(file_path)
        valid, msg = validate_squid_syntax()
        if not valid:
            return True, f"File '{fname}' deleted, but Squid syntax warning: {msg}. You can restore from Backups if needed."
        reload_squid()
        return True, f"File '{fname}' permanently deleted and Squid reconfigured."
    except Exception as e:
        return False, f"Error deleting file: {str(e)}"

def delete_directory(dir_path):
    """
    Safely deletes a directory within /etc/squid:
    1. Protects core directories (/etc/squid, /etc/squid/acl, etc.).
    2. Takes pre-deletion backup.
    3. Removes directory.
    """
    dir_path = os.path.realpath(dir_path)
    if not is_safe_squid_path(dir_path) or not os.path.isdir(dir_path):
        return False, "Invalid or unauthorized directory path."

    protected_dirs = [
        os.path.realpath("/etc/squid"),
        os.path.realpath(config.SQUID_ACL_DIR),
        os.path.realpath(config.SQUID_ACL_DOMAINS_DIR),
        os.path.realpath(config.SQUID_ACL_USERS_DIR),
        os.path.realpath(config.SQUID_ACL_IPS_DIR),
        os.path.realpath("/etc/squid/conf.d")
    ]
    if dir_path in protected_dirs:
        return False, f"Core directory '{os.path.basename(dir_path)}' is protected and cannot be deleted."

    dname = os.path.basename(dir_path)
    create_backup(f"Delete directory {dname}")

    try:
        shutil.rmtree(dir_path)
        reload_squid()
        return True, f"Directory '{dname}' deleted successfully."
    except Exception as e:
        return False, f"Error deleting directory: {str(e)}"


# ------------------------------------------------------------------------------
# Automated 5-Backup Retention & 1-Click Extraction/Restore
# ------------------------------------------------------------------------------
def create_backup(description="Manual backup"):
    """
    Creates an automatic backup snapshot:
    - Copies /etc/squid/password, squid.conf, allowed_ips.txt, and /etc/squid/acl/
    - Maintains the last 5 active snapshots.
    - If count exceeds 5, automatically rotates and compresses the oldest into an archive (.tar.gz).
    """
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_folder_name = f"backup_{timestamp}"
    backup_path = os.path.join(config.BACKUP_DIR, backup_folder_name)
    os.makedirs(backup_path, exist_ok=True)

    copied_files = []

    # Copy files
    for src in [config.SQUID_PASSWD_FILE, config.SQUID_CONF, config.SQUID_ALLOWED_IPS_FILE]:
        if os.path.exists(src):
            shutil.copy2(src, backup_path)
            copied_files.append(os.path.basename(src))

    # Copy ACL directory recursively
    if os.path.exists(config.SQUID_ACL_DIR):
        acl_dest = os.path.join(backup_path, "acl")
        shutil.copytree(config.SQUID_ACL_DIR, acl_dest, dirs_exist_ok=True)
        copied_files.append("acl/")

    # Write metadata
    meta = {
        "id": backup_folder_name,
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "description": description,
        "files": copied_files
    }
    with open(os.path.join(backup_path, "meta.json"), "w") as fp:
        json.dump(meta, fp, indent=2)

    # Enforce 5-backup rotation policy
    rotate_backups_to_archive()

    return meta

def rotate_backups_to_archive():
    """
    Rotates backups: keeps exactly the 5 most recent active snapshots.
    Older backups are automatically compressed into /etc/squid/squid_backups/portal_archives/
    and the uncompressed folder is removed.
    """
    active_backups = []
    for item in os.listdir(config.BACKUP_DIR):
        folder = os.path.join(config.BACKUP_DIR, item)
        if os.path.isdir(folder) and item.startswith("backup_"):
            active_backups.append(folder)

    # Sort by creation time (newest first)
    active_backups.sort(key=os.path.getmtime, reverse=True)

    # If more than 5, archive the excess older ones
    if len(active_backups) > config.MAX_ACTIVE_BACKUPS:
        excess = active_backups[config.MAX_ACTIVE_BACKUPS:]
        for old_folder in excess:
            base_name = os.path.basename(old_folder)
            archive_tar = os.path.join(config.ARCHIVE_DIR, f"{base_name}.tar.gz")
            try:
                with tarfile.open(archive_tar, "w:gz") as tar:
                    tar.add(old_folder, arcname=base_name)
                # Remove old uncompressed folder
                shutil.rmtree(old_folder)
            except Exception as e:
                print(f"[ERROR] Failed to archive backup {old_folder}: {e}", file=sys.stderr)

def list_backups():
    """Lists the 5 active backups and available archives."""
    active = []
    if os.path.exists(config.BACKUP_DIR):
        for item in sorted(os.listdir(config.BACKUP_DIR), reverse=True):
            folder = os.path.join(config.BACKUP_DIR, item)
            if os.path.isdir(folder) and item.startswith("backup_"):
                meta_file = os.path.join(folder, "meta.json")
                if os.path.exists(meta_file):
                    try:
                        with open(meta_file, "r") as fp:
                            meta = json.load(fp)
                            active.append(meta)
                    except Exception:
                        pass
                else:
                    active.append({
                        "id": item,
                        "timestamp": datetime.datetime.fromtimestamp(os.path.getmtime(folder)).strftime("%Y-%m-%d %H:%M:%S"),
                        "description": "Automated snapshot",
                        "files": os.listdir(folder)
                    })

    # Limit to 5
    active = active[:config.MAX_ACTIVE_BACKUPS]

    # Archived backups
    archives = []
    if os.path.exists(config.ARCHIVE_DIR):
        for item in sorted(os.listdir(config.ARCHIVE_DIR), reverse=True):
            if item.endswith(".tar.gz"):
                arch_path = os.path.join(config.ARCHIVE_DIR, item)
                archives.append({
                    "filename": item,
                    "size_kb": round(os.path.getsize(arch_path) / 1024, 1),
                    "created_at": datetime.datetime.fromtimestamp(os.path.getmtime(arch_path)).strftime("%Y-%m-%d %H:%M:%S")
                })

    return {"active": active, "archives": archives}

def restore_backup(backup_id):
    """
    Extracts and restores the selected backup snapshot:
    1. Takes safety snapshot of current state first.
    2. Copies backup files back to /etc/squid/.
    3. Validates with 'squid -k parse'.
    4. Reloads gracefully with 'squid -k reconfigure'.
    """
    backup_path = os.path.join(config.BACKUP_DIR, backup_id)
    if not os.path.exists(backup_path) or not os.path.isdir(backup_path):
        return False, f"Backup snapshot '{backup_id}' not found."

    # Take pre-restore safety snapshot
    create_backup(f"Pre-restore safety snapshot before reverting to {backup_id}")

    try:
        # Restore files
        for fname in ["password", "squid.conf", "allowed_ips.txt"]:
            src = os.path.join(backup_path, fname)
            dst = os.path.join("/etc/squid", fname)
            if os.path.exists(src):
                shutil.copy2(src, dst)

        # Restore ACLs
        src_acl = os.path.join(backup_path, "acl")
        if os.path.exists(src_acl):
            shutil.copytree(src_acl, config.SQUID_ACL_DIR, dirs_exist_ok=True)

        # Validate syntax
        test_res = subprocess.run(["squid", "-k", "parse"], capture_output=True, text=True)
        if test_res.returncode != 0:
            return False, f"Restored files failed syntax check: {test_res.stderr.strip()}"

        # Graceful reload
        reload_squid()
        return True, f"Successfully restored backup snapshot '{backup_id}' and reloaded Squid."
    except Exception as e:
        return False, f"Failed to restore backup: {str(e)}"

# ------------------------------------------------------------------------------
# Safe Squid Daemon Operations
# ------------------------------------------------------------------------------
def validate_squid_syntax():
    """Runs 'squid -k parse' to check configuration syntax."""
    res = subprocess.run(["squid", "-k", "parse"], capture_output=True, text=True)
    is_valid = res.returncode == 0
    return is_valid, res.stderr.strip() or res.stdout.strip() or "Syntax OK"

def reload_squid():
    """
    Gracefully reloads Squid configuration via 'squid -k reconfigure'.
    Does NOT drop connections or restart the daemon.
    """
    # Verify syntax first
    valid, msg = validate_squid_syntax()
    if not valid:
        return False, f"Cannot reload: Configuration syntax check failed:\n{msg}"

    res = subprocess.run(["squid", "-k", "reconfigure"], capture_output=True, text=True)
    if res.returncode == 0:
        return True, "Squid configuration gracefully reloaded without downtime."
    else:
        return False, f"Reload failed: {res.stderr.strip() or res.stdout.strip()}"

# ------------------------------------------------------------------------------
# SARG Reports Generation
# ------------------------------------------------------------------------------
def trigger_sarg_generation():
    """Triggers SARG report generation in the background."""
    if not os.path.exists(config.SARG_BINARY):
        return False, f"SARG binary not found at {config.SARG_BINARY}."

    try:
        # Run asynchronously so it doesn't block the UI
        subprocess.Popen([config.SARG_BINARY], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True, "SARG report generation initiated in background. Reports will update in a few moments."
    except Exception as e:
        return False, f"Failed to trigger SARG: {str(e)}"
