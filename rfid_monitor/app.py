import os
import time
import json
import socket
import subprocess
import threading
import secrets
import urllib.parse
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from http.cookies import SimpleCookie

# User Credentials
ADMIN_USER = "admin"
ADMIN_PASS = "Admin@123"

# Sessions storage in-memory: token -> timestamp
ACTIVE_SESSIONS = set()

# Target RFID Readers in Delhi Office
RFID_DEVICES = [
    {"id": "rfid_1", "name": "FIRSTFLOOR", "ip": "192.168.29.18", "location": "Delhi Office • First Floor"},
    {"id": "rfid_2", "name": "BASEMENT", "ip": "192.168.29.22", "location": "Delhi Office • Basement"},
    {"id": "rfid_3", "name": "Offsec Room oth Floor", "ip": "192.168.29.25", "location": "Delhi Office • 0th Floor"},
    {"id": "rfid_4", "name": "Conference 0th Floor", "ip": "192.168.29.26", "location": "Delhi Office • 0th Floor"}
]

status_store = {
    d["id"]: {
        "id": d["id"],
        "name": d["name"],
        "ip": d["ip"],
        "location": d["location"],
        "status": "CHECKING",
        "latency_ms": 0.0,
        "http_code": 0,
        "last_checked": "",
        "uptime_percent": 100.0,
        "history": []
    }
    for d in RFID_DEVICES
}

alerts_log = []

def check_device(dev):
    ip = dev["ip"]
    dev_id = dev["id"]
    record = status_store[dev_id]
    
    t_start = time.time()
    is_online = False
    latency = 0.0
    http_status = 0
    
    # Check 1: ICMP Ping
    try:
        p = subprocess.run(['ping', '-c', '1', '-W', '1', ip], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if p.returncode == 0:
            is_online = True
            latency = round((time.time() - t_start) * 1000, 1)
    except Exception:
        pass

    # Check 2: HTTP Port 80 Check
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.8)
        if s.connect_ex((ip, 80)) == 0:
            is_online = True
            http_status = 200
            if latency == 0.0:
                latency = round((time.time() - t_start) * 1000, 1)
        s.close()
    except Exception:
        pass

    now_str = datetime.now().strftime("%H:%M:%S")
    prev_status = record["status"]
    current_status = "ONLINE" if is_online else "OFFLINE"
    
    record["latency_ms"] = latency if is_online else 0.0
    record["http_code"] = http_status
    record["last_checked"] = now_str

    if prev_status != "CHECKING" and prev_status != current_status:
        timestamp = datetime.now().strftime("%H:%M:%S")
        if current_status == "OFFLINE":
            alerts_log.insert(0, {"time": timestamp, "type": "DANGER", "msg": f"ALERT: {dev['name']} ({ip}) went OFFLINE!"})
        else:
            alerts_log.insert(0, {"time": timestamp, "type": "SUCCESS", "msg": f"RECOVERED: {dev['name']} ({ip}) is back ONLINE ({latency}ms)."})

    record["status"] = current_status
    record["history"].append(1 if is_online else 0)
    if len(record["history"]) > 60:
        record["history"].pop(0)
    record["uptime_percent"] = round((sum(record["history"]) / len(record["history"])) * 100, 1)

def monitoring_loop():
    while True:
        threads = []
        for dev in RFID_DEVICES:
            t = threading.Thread(target=check_device, args=(dev,))
            threads.append(t)
            t.start()
        for t in threads:
            t.join()
        time.sleep(3)

LOGIN_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Delhi Office RFID Monitor — Login</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #0B0F17;
            --surface: #111827;
            --border: #1F2937;
            --text-main: #F9FAFB;
            --text-muted: #9CA3AF;
            --blue: #2563EB;
            --blue-hover: #1D4ED8;
            --red: #EF4444;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Inter', -apple-system, sans-serif;
            background-color: var(--bg);
            color: var(--text-main);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .login-card {
            background: var(--surface);
            border: 1px solid #374151;
            border-radius: 20px;
            width: 100%;
            max-width: 420px;
            padding: 36px 32px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5);
        }
        .logo-badge {
            width: 52px;
            height: 52px;
            background: rgba(37, 99, 235, 0.15);
            border: 1px solid rgba(37, 99, 235, 0.4);
            border-radius: 14px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 26px;
            margin-bottom: 20px;
        }
        h2 {
            font-size: 22px;
            font-weight: 800;
            letter-spacing: -0.5px;
            margin-bottom: 6px;
        }
        p.subtitle {
            color: var(--text-muted);
            font-size: 13px;
            margin-bottom: 24px;
        }
        .form-group {
            margin-bottom: 18px;
        }
        label {
            display: block;
            font-size: 13px;
            font-weight: 600;
            margin-bottom: 7px;
            color: #D1D5DB;
        }
        input[type="text"], input[type="password"] {
            width: 100%;
            padding: 12px 14px;
            background: #0B0F17;
            border: 1px solid #374151;
            border-radius: 10px;
            color: #fff;
            font-size: 14px;
            outline: none;
            transition: all 0.2s ease;
        }
        input:focus {
            border-color: var(--blue);
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.25);
        }
        .error-msg {
            background: rgba(239, 68, 68, 0.12);
            border: 1px solid rgba(239, 68, 68, 0.35);
            color: #F87171;
            padding: 10px 14px;
            border-radius: 8px;
            font-size: 12.5px;
            margin-bottom: 18px;
            display: none;
        }
        button.btn-login {
            width: 100%;
            padding: 13px;
            background: var(--blue);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.2s ease;
            margin-top: 6px;
        }
        button.btn-login:hover {
            background: var(--blue-hover);
        }
        .footer-note {
            text-align: center;
            margin-top: 24px;
            font-size: 11.5px;
            color: #6B7280;
        }
    </style>
</head>
<body>
    <div class="login-card">
        <div class="logo-badge">🛡️</div>
        <h2>Delhi Office RFID Monitor</h2>
        <p class="subtitle">Enter administrative credentials to access real-time reader health & telemetry.</p>
        
        <div id="errorBox" class="error-msg">Invalid username or password. Please try again.</div>

        <form action="/login" method="POST">
            <div class="form-group">
                <label for="username">Username</label>
                <input type="text" id="username" name="username" placeholder="e.g. admin" required autofocus>
            </div>
            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" name="password" placeholder="••••••••••••" required>
            </div>
            <button type="submit" class="btn-login">Sign In to Dashboard →</button>
        </form>

        <div class="footer-note">
            Confidential • Innspark Infrastructure Monitoring Portal
        </div>
    </div>
    <script>
        if (window.location.search.includes('error=1')) {
            document.getElementById('errorBox').style.display = 'block';
        }
    </script>
</body>
</html>
"""

DASHBOARD_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Delhi Office — RFID Readers Live Health Monitor</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #0B0F17;
            --surface: #111827;
            --border: #374151;
            --text-main: #F9FAFB;
            --text-muted: #9CA3AF;
            --green: #10B981;
            --green-glow: rgba(16, 185, 129, 0.25);
            --red: #EF4444;
            --red-glow: rgba(239, 68, 68, 0.35);
            --blue: #3B82F6;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Inter', -apple-system, sans-serif;
            background-color: var(--bg);
            color: var(--text-main);
            padding: 30px 20px;
            min-height: 100vh;
        }
        .container {
            max-width: 1100px;
            margin: 0 auto;
        }
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 24px;
            border-bottom: 1px solid var(--border);
            margin-bottom: 30px;
        }
        .header h1 {
            font-size: 24px;
            font-weight: 800;
            letter-spacing: -0.5px;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .header-sub {
            color: var(--text-muted);
            font-size: 13px;
            margin-top: 4px;
        }
        .header-actions {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .live-pulse {
            display: flex;
            align-items: center;
            gap: 8px;
            background: rgba(16, 185, 129, 0.1);
            border: 1px solid rgba(16, 185, 129, 0.3);
            color: var(--green);
            padding: 6px 14px;
            border-radius: 9999px;
            font-size: 12px;
            font-weight: 600;
        }
        .pulse-dot {
            width: 8px;
            height: 8px;
            background: var(--green);
            border-radius: 50%;
            box-shadow: 0 0 10px var(--green);
            animation: blink 1.5s infinite;
        }
        @keyframes blink { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.4; transform: scale(0.85); } }
        .btn-logout {
            background: #1F2937;
            border: 1px solid #374151;
            color: #D1D5DB;
            text-decoration: none;
            padding: 6px 14px;
            border-radius: 8px;
            font-size: 12px;
            font-weight: 600;
            transition: all 0.2s;
        }
        .btn-logout:hover {
            background: #374151;
            color: #fff;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 20px;
            margin-bottom: 35px;
        }
        .card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 22px;
            position: relative;
            transition: all 0.25s ease;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
        }
        .card:hover {
            transform: translateY(-2px);
            border-color: #4B5563;
        }
        .card.card-online {
            border-top: 4px solid var(--green);
        }
        .card.card-offline {
            border-top: 4px solid var(--red);
            background: linear-gradient(180deg, rgba(239,68,68,0.08) 0%, var(--surface) 100%);
            box-shadow: 0 0 25px var(--red-glow);
            animation: alertPulse 2s infinite;
        }
        @keyframes alertPulse {
            0%, 100% { box-shadow: 0 0 15px var(--red-glow); }
            50% { box-shadow: 0 0 35px rgba(239, 68, 68, 0.6); }
        }
        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 16px;
        }
        .card-title {
            font-size: 16px;
            font-weight: 700;
        }
        .card-loc {
            font-size: 12px;
            color: var(--text-muted);
            margin-top: 2px;
        }
        .status-badge {
            font-size: 11px;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 6px;
            letter-spacing: 0.5px;
            display: flex;
            align-items: center;
            gap: 6px;
        }
        .badge-online {
            background: rgba(16, 185, 129, 0.15);
            color: var(--green);
            border: 1px solid rgba(16, 185, 129, 0.4);
        }
        .badge-offline {
            background: rgba(239, 68, 68, 0.2);
            color: var(--red);
            border: 1px solid rgba(239, 68, 68, 0.5);
        }
        .ip-address {
            font-family: 'JetBrains Mono', monospace;
            font-size: 13px;
            color: #60A5FA;
            background: #1E293B;
            padding: 6px 10px;
            border-radius: 8px;
            display: inline-block;
            margin-bottom: 16px;
        }
        .meta-row {
            display: flex;
            justify-content: space-between;
            font-size: 12px;
            padding: 8px 0;
            border-top: 1px solid rgba(255, 255, 255, 0.05);
        }
        .meta-label {
            color: var(--text-muted);
        }
        .meta-val {
            font-weight: 600;
            font-family: 'JetBrains Mono', monospace;
        }
        .alert-section {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 20px 24px;
        }
        .alert-header {
            font-size: 14px;
            font-weight: 700;
            margin-bottom: 14px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .alert-list {
            list-style: none;
            max-height: 200px;
            overflow-y: auto;
        }
        .alert-item {
            font-size: 12px;
            padding: 8px 12px;
            border-radius: 6px;
            margin-bottom: 8px;
            display: flex;
            gap: 12px;
            font-family: 'JetBrains Mono', monospace;
        }
        .alert-item.DANGER {
            background: rgba(239, 68, 68, 0.15);
            color: #FCA5A5;
            border-left: 3px solid var(--red);
        }
        .alert-item.SUCCESS {
            background: rgba(16, 185, 129, 0.15);
            color: #6EE7B7;
            border-left: 3px solid var(--green);
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div>
                <h1>🏢 Delhi Office — RFID Readers Live Monitor</h1>
                <div class="header-sub">Continuous Real-Time Subnet Probe (192.168.29.0/23) • Auto-Refresh every 3s</div>
            </div>
            <div class="header-actions">
                <div class="live-pulse">
                    <div class="pulse-dot"></div>
                    LIVE POLLING
                </div>
                <a href="/logout" class="btn-logout">Sign Out ⎋</a>
            </div>
        </div>

        <div class="grid" id="grid"></div>

        <div class="alert-section">
            <div class="alert-header">
                <span>📋 Incident & State Change Event Log</span>
            </div>
            <ul class="alert-list" id="alerts">
                <li style="color: var(--text-muted); font-size: 12px; padding: 6px 0;">No state change incidents recorded yet. All devices healthy.</li>
            </ul>
        </div>
    </div>

    <script>
        async function updateDashboard() {
            try {
                const res = await fetch('/api/status');
                if (res.status === 401) {
                    window.location.href = '/login';
                    return;
                }
                const data = await res.json();
                
                const grid = document.getElementById('grid');
                grid.innerHTML = '';
                
                Object.values(data.devices).forEach(dev => {
                    const isOnline = dev.status === 'ONLINE';
                    const card = document.createElement('div');
                    card.className = `card ${isOnline ? 'card-online' : 'card-offline'}`;
                    card.innerHTML = `
                        <div class="card-header">
                            <div>
                                <div class="card-title">${dev.name}</div>
                                <div class="card-loc">${dev.location}</div>
                            </div>
                            <div class="status-badge ${isOnline ? 'badge-online' : 'badge-offline'}">
                                <span style="font-size: 14px;">${isOnline ? '●' : '▲'}</span>
                                ${dev.status}
                            </div>
                        </div>
                        <div class="ip-address">${dev.ip}</div>
                        <div class="meta-row">
                            <span class="meta-label">Latency (RTT)</span>
                            <span class="meta-val" style="color: ${isOnline ? '#34D399' : '#EF4444'};">${isOnline ? dev.latency_ms + ' ms' : 'Timeout'}</span>
                        </div>
                        <div class="meta-row">
                            <span class="meta-label">Card Sync HTTP Port</span>
                            <span class="meta-val" style="color: ${dev.http_code === 200 ? '#34D399' : '#EF4444'};">${dev.http_code === 200 ? 'HTTP 200 (Active)' : 'Closed'}</span>
                        </div>
                        <div class="meta-row">
                            <span class="meta-label">Uptime Reliability</span>
                            <span class="meta-val">${dev.uptime_percent}%</span>
                        </div>
                        <div class="meta-row">
                            <span class="meta-label">Last Polled</span>
                            <span class="meta-val">${dev.last_checked}</span>
                        </div>
                    `;
                    grid.appendChild(card);
                });

                const alertUl = document.getElementById('alerts');
                if (data.alerts && data.alerts.length > 0) {
                    alertUl.innerHTML = data.alerts.map(a => `
                        <li class="alert-item ${a.type}">
                            <span>[${a.time}]</span>
                            <span>${a.msg}</span>
                        </li>
                    `).join('');
                }
            } catch (err) {
                console.error('Fetch error:', err);
            }
        }

        setInterval(updateDashboard, 3000);
        updateDashboard();
    </script>
</body>
</html>
"""

class MonitorHandler(BaseHTTPRequestHandler):
    def is_authenticated(self):
        cookie_header = self.headers.get('Cookie')
        if not cookie_header:
            return False
        cookie = SimpleCookie(cookie_header)
        if 'auth_token' in cookie:
            token = cookie['auth_token'].value
            return token in ACTIVE_SESSIONS
        return False

    def do_GET(self):
        url_path = self.path.split('?')[0]
        if url_path == '/login':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(LOGIN_PAGE.encode('utf-8'))
            return
        elif url_path == '/logout':
            cookie_header = self.headers.get('Cookie')
            if cookie_header:
                cookie = SimpleCookie(cookie_header)
                if 'auth_token' in cookie:
                    ACTIVE_SESSIONS.discard(cookie['auth_token'].value)
            self.send_response(302)
            self.send_header('Location', '/login')
            self.send_header('Set-Cookie', 'auth_token=; Max-Age=0; Path=/')
            self.end_headers()
            return
        elif url_path == '/api/status':
            if not self.is_authenticated():
                self.send_response(401)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(b'{"error": "Unauthorized"}')
                return
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            payload = {
                "devices": status_store,
                "alerts": alerts_log[:20]
            }
            self.wfile.write(json.dumps(payload).encode('utf-8'))
            return
        elif url_path == '/':
            if not self.is_authenticated():
                self.send_response(302)
                self.send_header('Location', '/login')
                self.end_headers()
                return
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(DASHBOARD_PAGE.encode('utf-8'))
            return
        else:
            self.send_response(404)
            self.end_headers()

    def do_HEAD(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()

    def do_POST(self):
        url_path = self.path.split('?')[0]
        if url_path == '/login':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = urllib.parse.parse_qs(post_data)
            
            user = params.get('username', [''])[0]
            pwd = params.get('password', [''])[0]
            
            if user == ADMIN_USER and pwd == ADMIN_PASS:
                token = secrets.token_hex(16)
                ACTIVE_SESSIONS.add(token)
                self.send_response(302)
                self.send_header('Location', '/')
                self.send_header('Set-Cookie', f'auth_token={token}; Path=/; HttpOnly')
                self.end_headers()
            else:
                self.send_response(302)
                self.send_header('Location', '/login?error=1')
                self.end_headers()
            return
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        return

def start_server(port=9099):
    monitor_thread = threading.Thread(target=monitoring_loop, daemon=True)
    monitor_thread.start()
    
    server = HTTPServer(('0.0.0.0', port), MonitorHandler)
    print(f"[*] Secure RFID Monitor running on port {port}")
    server.serve_forever()

if __name__ == '__main__':
    start_server(port=9099)
