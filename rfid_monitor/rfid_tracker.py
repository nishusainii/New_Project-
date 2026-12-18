import time
import json
import socket
import subprocess
import threading
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler

# 4 Target RFID Readers in Delhi Office
RFID_DEVICES = [
    {"id": "rfid_1", "name": "FIRSTFLOOR", "ip": "192.168.29.18", "location": "Delhi Office • First Floor"},
    {"id": "rfid_2", "name": "BASEMENT", "ip": "192.168.29.22", "location": "Delhi Office • Basement"},
    {"id": "rfid_3", "name": "Offsec Room oth Floor", "ip": "192.168.29.25", "location": "Delhi Office • 0th Floor"},
    {"id": "rfid_4", "name": "Conference 0th Floor", "ip": "192.168.29.26", "location": "Delhi Office • 0th Floor"}
]

# In-memory status store
status_store = {
    d["id"]: {
        "id": d["id"],
        "name": d["name"],
        "ip": d["ip"],
        "location": d["location"],
        "status": "CHECKING",
        "latency_ms": 0.0,
        "last_checked": "",
        "last_status_change": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "uptime_percent": 100.0,
        "consecutive_failures": 0,
        "history": []
    }
    for d in RFID_DEVICES
}

alerts_log = []

def send_desktop_notification(title, message):
    try:
        subprocess.run(['notify-send', '-u', 'critical', '-t', '10000', title, message], check=False)
    except Exception:
        pass

def check_device(dev):
    ip = dev["ip"]
    dev_id = dev["id"]
    record = status_store[dev_id]
    
    t_start = time.time()
    is_online = False
    latency = 0.0
    
    # Check 1: Quick Ping
    try:
        p = subprocess.run(['ping', '-c', '1', '-W', '1', ip], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if p.returncode == 0:
            is_online = True
            latency = round((time.time() - t_start) * 1000, 1)
    except Exception:
        pass

    # Check 2: HTTP Port 80 (TCP fallback verification)
    if not is_online:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1.0)
            if s.connect_ex((ip, 80)) == 0:
                is_online = True
                latency = round((time.time() - t_start) * 1000, 1)
            s.close()
        except Exception:
            pass

    now_str = datetime.now().strftime("%H:%M:%S")
    prev_status = record["status"]
    current_status = "ONLINE" if is_online else "OFFLINE"
    
    record["latency_ms"] = latency if is_online else 0.0
    record["last_checked"] = now_str

    if is_online:
        record["consecutive_failures"] = 0
    else:
        record["consecutive_failures"] += 1

    # Status Change & Alerting Trigger
    if prev_status != "CHECKING" and prev_status != current_status:
        record["last_status_change"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if current_status == "OFFLINE":
            alert_msg = f"ALERT: {dev['name']} ({ip}) went OFFLINE!"
            alerts_log.insert(0, {"time": timestamp, "type": "DANGER", "msg": alert_msg})
            send_desktop_notification("🚨 RFID Reader OFFLINE", f"{dev['name']} ({ip})\nLocation: {dev['location']}\nStatus: No response on network!")
        elif current_status == "ONLINE":
            alert_msg = f"RECOVERED: {dev['name']} ({ip}) is back ONLINE."
            alerts_log.insert(0, {"time": timestamp, "type": "SUCCESS", "msg": alert_msg})
            send_desktop_notification("✅ RFID Reader RECOVERED", f"{dev['name']} ({ip})\nStatus: Responding normally ({latency} ms)")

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
        time.sleep(3)  # Probe every 3 seconds for instant responsiveness

HTML_TEMPLATE = """<!DOCTYPE html>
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
            --surface-hover: #1F2937;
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
                <h1>🏢 Delhi Office — RFID Readers Live Health Monitor</h1>
                <div class="header-sub">Continuous Real-Time Subnet Probe (192.168.29.0/23) • Auto-Refresh every 3s</div>
            </div>
            <div class="live-pulse">
                <div class="pulse-dot"></div>
                LIVE POLLING ACTIVE
            </div>
        </div>

        <div class="grid" id="grid">
            <!-- Populated via JavaScript -->
        </div>

        <div class="alert-section">
            <div class="alert-header">
                <span>📋 Incident & State Change Event Log</span>
            </div>
            <ul class="alert-list" id="alerts">
                <li style="color: var(--text-muted); font-size: 12px; padding: 6px 0;">No state change incidents recorded yet. All devices healthy.</li>
            </ul>
        </div>
    </div>

    <!-- Audio Beep Alarm for Offline Event -->
    <audio id="alarmAudio" src="data:audio/wav;base64,UklGRl9vT19XQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YU"></audio>

    <script>
        let previousOfflineCount = 0;

        async function updateDashboard() {
            try {
                const res = await fetch('/api/status');
                const data = await res.json();
                
                const grid = document.getElementById('grid');
                grid.innerHTML = '';
                
                let currentOfflineCount = 0;

                Object.values(data.devices).forEach(dev => {
                    const isOnline = dev.status === 'ONLINE';
                    if (!isOnline) currentOfflineCount++;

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
                            <span class="meta-label">Health & Uptime</span>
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
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode('utf-8'))
        elif self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            payload = {
                "devices": status_store,
                "alerts": alerts_log[:20]
            }
            self.wfile.write(json.dumps(payload).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        return

def start_server(port=9099):
    monitor_thread = threading.Thread(target=monitoring_loop, daemon=True)
    monitor_thread.start()
    
    server = HTTPServer(('0.0.0.0', port), MonitorHandler)
    print(f"[*] RFID Health Monitor Platform is running on http://localhost:{port}/")
    print(f"[*] Monitoring 4 Readers: 192.168.29.18, 192.168.29.22, 192.168.29.25, 192.168.29.26")
    server.serve_forever()

if __name__ == '__main__':
    start_server(port=9099)
