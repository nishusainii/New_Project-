# 🛡️ Palo Alto Networks (PAN-OS) Master Engineering Reference Guide
**Source:** 11+ Hours Palo Alto Training Course (I-MEDITA Analysis) | **Scope:** Full End-to-End Curriculum (Modules 1–15) | **Author:** Nishu Saini

---

## 📌 Master Curriculum Map

| Module | Curriculum Topic | Core Architectural Highlights |
| :--- | :--- | :--- |
| **Module 1** | Firewall Evolution & Why NGFW? | Port hopping, SSL tunneling, stateful limitations, Layer 7 inspection model. |
| **Module 2** | Palo Alto Architecture (SP3 Engine) | Single-Pass software engine, Control vs Data plane, NPE/SPE/SME hardware processors. |
| **Module 3** | Packet Processing Flow (Life of a Packet) | Ingress, Session Setup (Slow-Path), Fast-Path, App-ID, Content-ID, Egress NAT. |
| **Module 4** | Initial Setup & Commit Engine Lifecycle | MGT port (192.168.1.1), Candidate vs Running Config, Commit lock & validation. |
| **Module 5** | Security Zones & 5 Interface Modes | Layer 3, Virtual Wire (V-Wire), Layer 2, TAP, HA; Inter-zone vs Intra-zone defaults. |
| **Module 6** | Layer 3 Routing, Virtual Routers & VLANs | Virtual Routers (VR), 802.1Q Sub-interfaces, Static Routes, Path Monitoring (IP SLA), OSPF/BGP. |
| **Module 7** | Network Address Translation (NAT) Deep Dive | Source NAT (DIPP/Dynamic/Static), Destination NAT (Port Forwarding), U-Turn NAT. |
| **Module 8** | App-ID™ (Application Identification) | Layer 7 decoders, heuristics, App-ID dependency, Policy Optimizer, App Groups. |
| **Module 9** | Content-ID™ & Security Profiles Suite | Antivirus, Anti-Spyware (DNS Sinkholing), Vulnerability (IPS), URL Filtering, File Blocking, DLP. |
| **Module 10** | WildFire™ Cloud Threat Intelligence | Zero-Day malware detonation, 5-min global signatures, Patient Zero, WF-500 private cloud. |
| **Module 11** | User-ID™ (Identity-Based Enforcement) | Active Directory WMI/WinRM integration, Syslog listener, GlobalProtect, User-ID Agent. |
| **Module 12** | SSL/TLS Decryption Architecture | Inbound Inspection (Internal servers), SSL Forward Proxy (Outbound clients), Decryption Exclusions. |
| **Module 13** | Site-to-Site & GlobalProtect™ VPNs | IPsec VPN (IKEv1/IKEv2 Phase 1 & 2), GlobalProtect Portal & Gateway, Split/Full Tunnel. |
| **Module 14** | High Availability (HA) & Clustering | Active/Passive & Active/Active, HA1 (Control) & HA2 (Data), HSCI link, Preemption, Failover triggers. |
| **Module 15** | Hardware Models, Port Matrix & Panorama | PA-220 to PA-7000 series, VM-Series, MGT/Console/HSCI ports, Centralized Panorama management. |

---

## 🏛️ Module 1: Firewall Evolution & Why Next-Generation Firewalls?
* **Legacy Port-Based Blindness:** Traditional stateful firewalls (Cisco ASA, router ACLs) inspect only 5-tuples (Source IP, Dest IP, Source Port, Dest Port, Protocol).
* **Port Hopping & Evasion:** Modern apps (BitTorrent, Skype, Telegram, Tor) dynamically negotiate high-order ports.
* **The Port 80/443 Problem:** Over 95% of enterprise traffic (SaaS, cloud storage, C2 channels) runs over HTTP (80) and HTTPS (443). Legacy firewalls cannot differentiate between legitimate AWS logins and malware data exfiltration over port 443.
* **The NGFW Paradigm:** Application Classification (**App-ID**) is the primary key. Traffic is classified by *Application*, *User*, and *Content* regardless of port, protocol, or SSL encryption.

---

## ⚙️ Module 2: Palo Alto Architecture (SP3 Engine & Hardware Processors)

```text
+===================================================================================================================+
|                                    PALO ALTO HARDWARE & SOFTWARE ARCHITECTURE (SP3)                               |
+===================================================================================================================+
|   ┌───────────────────────────────────────────────────────────────────────────────────────────────────────────┐   |
|   │                                    CONTROL PLANE (MANAGEMENT PLANE)                                       │   |
|   │   - Dedicated Multi-Core CPU & RAM (Completely isolated from traffic processing)                          │   |
|   │   - Dedicated Hard Drive / SSD for Logging, Reporting, PAN-OS System Image, and Configuration Database    │   |
|   │   - Handles: Web GUI (HTTPS:443), CLI (SSH/Console), API, Dynamic Routing Protocols, Panorama Sync       │   |
|   └───────────────────────────────────────────────────────────────────────────────────────────────────────────┘   |
|                                                     ▲                                                             |
|                                 Internal High-Speed Bus (Heartbeats/Sync)                                         |
|                                                     ▼                                                             |
|   ┌───────────────────────────────────────────────────────────────────────────────────────────────────────────┐   |
|   │                                         DATA PLANE (DATAPATH)                                             │   |
|   │   ┌───────────────────────────┐    ┌───────────────────────────┐    ┌─────────────────────────────────┐   │   |
|   │   │ NETWORK PROCESSOR (NPE)   │    │ SECURITY PROCESSOR (SPE)  │    │ SIGNATURE MATCHING ENGINE (SME) │   │   |
|   │   │ • Route & MAC Lookup      │    │ • Hardware SSL/TLS Crypto │    │ • Custom ASIC Match Engine (ME) │   │   |
|   │   │ • Layer 2 - Layer 4 QoS   │    │ • IPsec VPN Acceleration  │    │ • Deep Packet IPS & Vulnerability│  │   |
|   │   │ • Hardware NAT Rewriting  │    │ • Hardware Decryption     │    │ • Antivirus & Anti-Spyware Scan │   │   |
|   │   │ • Flow Control & Session  │    │   (Forward & Inbound Proxy)│   │ • Uniform Regex Signature Scan  │   │   |
|   │   └───────────────────────────┘    └───────────────────────────┘    └─────────────────────────────────┘   │   |
|   │                                                 ▲                                                         │   |
|   │   ┌─────────────────────────────────────────────┴─────────────────────────────────────────────────────┐   │   |
|   │   │                           MULTI-CORE SECURITY ENGINE (DATA PLANE CPU)                             │   │   |
|   │   │ • App-ID Classification (L7 Decoder)   • User-ID Mapping Engine       • Policy Rule Evaluation    │   │   |
|   │   │ • Stateful Session Table Lookup        • Threat Content Inspection   • QoS / Bandwidth Shaping   │   │   |
|   │   └───────────────────────────────────────────────────────────────────────────────────────────────────┘   │   |
|   └───────────────────────────────────────────────────────────────────────────────────────────────────────────┘   |
+===================================================================================================================+
```

### Hardware Processor Subsystems:
* **Network Processor (NPE):** Dedicated ASIC managing Layer 2 switching, Layer 3 routing, MAC table lookup, hardware NAT address rewriting, and QoS tagging. Offloads basic networking from CPU.
* **Security Processor (SPE):** Hardware cryptographic acceleration for SSL/TLS decryption (inbound & outbound) and IPsec VPN tunneling. Prevents CPU exhaustion during heavy crypto loads.
* **Signature Matching Engine (SME):** Purpose-built Match Engine (ME) ASICs running high-speed parallel Regular Expression (RegEx) matching for Content-ID threat scans.
* **Multi-Core Security Engine:** High-performance multicore data plane processors dedicated to Layer 7 App-ID protocol decoders, User-ID mapping, and security rule evaluation.

---

## 🔄 Module 3: Packet Processing Flow (Life of a Packet)

```text
[ INGRESS STAGE ]
1. Ingress Packet Arrival --> L2/L3 Header Sanity Check --> Determine Ingress Interface & Zone
2. Check State Table for Active Session:
   ├── [ SESSION MATCH FOUND: FAST PATH ]
   │    - Validate TCP Sequence & Ack Numbers --> Fast-Path Flow to Content-ID
   └── [ NO SESSION MATCH: SLOW PATH / NEW SYN PACKET ]
        - Forwarding Route Lookup & Egress Interface/Zone Determination
        - NAT Policy Evaluation (Pre-NAT Source/Dest vs Post-NAT Mapping)
        - Security Policy Rulebase Evaluation (Top-to-Bottom First Match)
        - IF ALLOWED: Allocate Session ID, populate Session State Table
        - IF DENIED: Silently Drop or Send TCP Reset

[ APP-ID STAGE ]
3. Layer 7 Protocol Decoders Analyze Initial Packets (Payload Signatures & Behavioral Analysis)
4. Application Identified (e.g. SSL --> Facebook --> Facebook-Chat)
5. Dynamic Security Policy Re-evaluation based on confirmed App-ID

[ CONTENT-ID & SECURITY PROFILES STAGE ]
6. If SSL Decryption Enabled: Decrypt packet once using Hardware Crypto Engine (SPE)
7. Parallel Deep Inspection: Antivirus + Anti-Spyware + Vulnerability Protection + URL Filtering + File Blocking
8. Forward Unknown Suspicious Files to WildFire Cloud Sandbox

[ EGRESS STAGE ]
9. Apply NAT Translations (Source IP/Port DIPP, Static 1:1, or Destination NAT)
10. Egress Interface Packet Transmission & Log Generation at Session End
```

---

## 🛠️ Module 4: Initial Setup & Commit Engine Lifecycle
* **MGT Port Default:** `192.168.1.1/24`, credentials: `admin` / `admin`.
* **Serial Console:** `9600-8-N-1` (9600 baud, 8 data bits, no parity, 1 stop bit, no flow control).
* **Candidate Config vs. Running Config:** Changes made in Web GUI or CLI are saved into a draft *Candidate Configuration*. Running traffic continues on the active *Running Configuration*. Executing a **Commit** compiles rules into hardware ASICs.

---

## 🌐 Module 5: Security Zones & 5 Interface Modes
* **Intra-Zone Default (Allow):** Traffic within the same zone (Trust $\rightarrow$ Trust) is permitted by default.
* **Inter-Zone Default (Deny):** Traffic between different zones (Trust $\rightarrow$ Untrust) is dropped by default until an explicit security rule is committed.

| Interface Mode | Layer Operation | Description | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **Layer 3 (L3)** | Layer 3 (Routed) | Has IP addresses, participates in OSPF/BGP/Static routing, NAT, and VPN. | Standard firewall gateway, inter-VLAN routing. |
| **Virtual Wire (V-Wire)** | Layer 2 (Bump-in-Wire) | Zero IP/MAC addresses. Binds two ports logically together. | Transparent inline insertion without changing subnets. |
| **Layer 2 (L2)** | Layer 2 (Bridged) | Performs Layer 2 MAC forwarding and VLAN switching across ports. | Internal network segmentation without routing. |
| **TAP Mode** | Passive (SPAN) | Connects to switch mirror port; receives traffic copies. Cannot block. | POC evaluations, passive threat visibility. |
| **HA Mode** | Clustering | HA1 (Heartbeat/Config) and HA2 (Session state replication). | Active/Passive or Active/Active resilient clustering. |

---

## 🚦 Module 6: Layer 3 Routing, Virtual Routers & Path Monitoring
* **Virtual Routers (VR):** Logical routing instances inside PAN-OS (e.g., `default`).
* **802.1Q Sub-interfaces:** Single physical port (e.g., `ethernet1/2`) carries multiple tagged VLANs (e.g., `ethernet1/2.10` for VLAN 10, `ethernet1/2.20` for VLAN 20) with zone assignments and inter-VLAN security enforcement.
* **Static Routing:** Configured with Destination (`0.0.0.0/0`), Egress Interface, and Next-Hop IP.
* **Path Monitoring (Palo Alto IP SLA):** Attaches ICMP ping probes to next-hop IP destinations. Automatically withdraws static route on failure and fails over to backup ISP.

---

## 🔄 Module 7: Network Address Translation (NAT) Deep Dive
* **Dynamic IP and Port (DIPP / PAT):** Translates internal LAN subnets to a single public IP using dynamic ports (up to 64k sessions per IP).
* **Dynamic IP (No PAT):** 1-to-1 dynamic mapping from a public IP pool.
* **Static 1:1 NAT:** Permanent bi-directional 1-to-1 mapping for public servers.
* **Destination NAT (Port Forwarding):** Translates public destination IP/port to internal private server IP/port (e.g., Public IP:443 $\rightarrow$ 10.1.1.50:8443).
* **U-Turn NAT (Hairpinning):** Enables internal LAN clients to access internal DMZ servers via their public DNS/IP addresses.

---

## 🔍 Module 8: App-ID™ (Application Identification)
* **Application Decoders & Heuristics:** App-ID inspects packet payloads across the first 4–6 packets to classify application signatures.
* **Application Dependencies:** Ensures prerequisite applications (e.g., `ssl` and `facebook-base` for `facebook-chat`) are included in policies.
* **Policy Optimizer:** Built-in tool that analyzes legacy port-based rules, displays recognized App-IDs, and converts rules into least-privilege App-ID policies.

---

## 🛡️ Module 9: Content-ID™ & Security Profiles Suite
* **Antivirus:** Stream-based scanning across HTTP, HTTPS, FTP, SMB, SMTP, IMAP, POP3.
* **Anti-Spyware:** Blocks Command & Control (C2) botnets. Features **DNS Sinkholing** to divert malicious domain lookups to a decoy IP.
* **Vulnerability Protection:** IPS engine stopping buffer overflows, RCE, and OS exploits.
* **URL Filtering:** 80+ categories with actions: `allow`, `alert`, `block`, `continue` (warning page), `override` (password bypass).
* **File Blocking:** Inspects true file magic numbers to block risky file extensions (`.exe`, `.dll`, `.bat`, `.scr`, encrypted zips).
* **Data Filtering (DLP):** Scans outbound data streams for credit cards (Luhn algorithm), SSNs, and custom regex.

---

## ☁️ Module 10: WildFire™ Cloud Threat Intelligence & Sandboxing
* **Zero-Day Detonation:** Unknown files are streamed to the cloud sandbox, executed inside multi-OS virtual machines, and analyzed for malicious behavioral changes.
* **5-Minute Global Signatures:** Generates signatures and pushes them to all Palo Alto firewalls worldwide in under 5 minutes.
* **WF-500 Private Cloud:** On-premise hardware appliance for air-gapped or strictly regulated enterprise environments.

---

## 👤 Module 11: User-ID™ (Identity-Based Security)
* **Mapping Sources:** Active Directory Windows Security Event Logs (Events 4624/4625 via WMI/WinRM), Syslog listener (VPN/Wireless/RADIUS), Captive Portal, and GlobalProtect.
* **Group Mapping:** LDAP integration to map security rules directly to Active Directory domain groups.

---

## 🔐 Module 12: SSL/TLS Decryption Architecture
* **SSL Forward Proxy:** Man-in-the-Middle inspection of outbound employee traffic using an Enterprise Subordinate CA certificate.
* **SSL Inbound Inspection:** Inbound inspection of internal servers using their server certificates and private keys.
* **Decryption Exclusions:** Bypasses sensitive categories (e.g., `financial-services`, `health-and-medicine`) for compliance (HIPAA, GDPR).

---

## 🌐 Module 13: Site-to-Site & GlobalProtect™ VPNs
* **Site-to-Site IPsec VPN:** Route-based VPN using `tunnel.x` interfaces, IKE Phase 1 (ISAKMP authentication), and IKE Phase 2 (IPsec SA data encryption).
* **GlobalProtect Remote Access:** GlobalProtect Portal (client config & authentication) and GlobalProtect Gateway (tunnel termination, virtual IP assignment, Host Information Profile HIP checks).

---

## 🔁 Module 14: High Availability (HA) & Clustering
* **Active/Passive HA:** One active node, one standby node with sub-second failover.
* **Cluster Links:**
  * **HA1 (Control Link):** Heartbeats & configuration sync (TCP 28769 / 28260).
  * **HA2 (Data Link):** Real-time session state table & IPsec SA replication.
  * **HSCI Port:** 10G/40G High-Speed Chassis Interconnect.
* **Failover Mechanics:** Device Priority, Preemption, Link Monitoring, and Path Monitoring.

---

## 🏢 Module 15: Hardware Models & Panorama™ Centralized Management
* **Hardware Sizing:** PA-400/220 (Branch), PA-800/3200 (Enterprise), PA-5200/7000 (Data Center / Carrier Chassis), and VM-Series (Virtual).
* **Panorama Management:** Device Groups (Hierarchical policy management) and Templates / Template Stacks (Device & network configuration deployment across fleets).
