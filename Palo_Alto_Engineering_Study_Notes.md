# 📝 Palo Alto Firewall (PAN-OS) — Engineering Study Notes
**Scope:** Video Training Modules (00:00:00 to 02:40:00) | **Level:** PCNSA / PCNSE Fundamentals | **Author:** Nishu Saini

---

### **1. Why Next-Generation Firewalls (NGFW)?**
* **Traditional Firewalls (L3/L4 / Stateful Inspection):**
  * Only check **Source IP, Destination IP, Protocol, and Port Number**.
  * **Flaw:** Modern apps easily bypass them by using standard ports (e.g. tunneling over Port 80 HTTP / 443 HTTPS) or using dynamic port hopping (like BitTorrent, Skype).
* **Palo Alto NGFW Approach:**
  * Inspects traffic at **Layer 7 (Application Layer)**.
  * Security policies are based on **Application (App-ID) + User (User-ID) + Threat Content (Content-ID)**, NOT just port numbers.

---

### **2. Core Architecture: Single-Pass Parallel Processing (SP3)**
* **Legacy UTM (Multi-Pass Architecture):**
  * Packets go through separate engines sequentially: `Firewall -> IPS -> Antivirus -> URL Filtering`.
  * Packets are buffered, decoded, and re-encrypted multiple times $\rightarrow$ **Causes high latency and severe performance drop**.
* **Palo Alto SP3 (Single-Pass Architecture):**
  * Packet is decoded and inspected **only once**.
  * **App-ID**, **User-ID**, **Content-ID**, and **Policy Lookup** are scanned **in parallel** at the hardware level.
  * **Result:** Consistent throughput and deterministic low latency even with all security features enabled.

---

### **3. Hardware Plane Separation (Control Plane vs. Data Plane)**
* **Control / Management Plane:**
  * Has its **own dedicated CPU and RAM**.
  * Handles Web GUI, CLI, logging, reporting, APIs, and Panorama connection.
  * *Key Advantage:* Running heavy reports or admins logging in will **never slow down packet forwarding**.
* **Data Plane (Datapath):**
  * Has **separate dedicated network processing chips and ASICs**.
  * Handles routing, switching, signature matching, and packet forwarding at line rate.

---

### **4. The 4 Core Pillars of PAN-OS**
1. **App-ID:** Identifies what application is running (e.g., YouTube, Facebook, SSH) regardless of port or SSL encryption.
2. **User-ID:** Maps IP addresses to Active Directory / LDAP usernames. Lets you write rules like `Allow HR-Group access to SAP` instead of using IP subnets.
3. **Content-ID:** Deep packet inspection for security profiles (Antivirus, Anti-Spyware, Vulnerability Protection, File Blocking, URL Filtering).
4. **WildFire:** Cloud-based sandbox that runs suspicious unknown files in a virtual environment to detect zero-day malware and generates signatures globally within minutes.

---

### **5. Initial Setup & The Commit Engine**
* **Default IP:** `192.168.1.1` on the dedicated `MGT` port.
* **Default Login:** `admin` / `admin`.
* **Candidate Config vs. Running Config:**
  * Changes made in GUI/CLI are saved to **Candidate Configuration** (draft mode).
  * You must click **Commit** to compile and activate changes into the **Running Configuration**.
  * *Safety:* If you make an error, you can revert before committing.

---

### **6. Security Zones & 5 Interface Modes**
* **Intra-Zone Traffic** (Within the same zone, e.g., `Trust` to `Trust`): **ALLOWED** by default.
* **Inter-Zone Traffic** (Between different zones, e.g., `Trust` to `Untrust`): **BLOCKED (DENIED)** by default.

| Interface Mode | How It Works | Common Use Case |
| :--- | :--- | :--- |
| **Layer 3 (L3)** | Routed mode with IP addresses, routing protocols (OSPF/BGP), and Virtual Routers. | Standard firewall gateway, NAT, and VPN. |
| **Virtual Wire (V-Wire)** | Transparent inline mode. Pairs two ports without IP or MAC changes. | Dropping the firewall into existing network with zero IP changes. |
| **Layer 2 (L2)** | Performs L2 switching and VLAN bridging. | Internal segmentation switching. |
| **TAP Mode** | Connects to switch SPAN/mirror port for passive packet capture and visibility. | Network monitoring without blocking traffic. |
| **HA Mode** | Dedicated ports for High Availability cluster synchronization (HA1 Control, HA2 Data). | Redundant active/passive firewall pairs. |

---

### **7. Layer 3 Routing & Virtual Routers (VR)**
* **Virtual Router (VR):** A logical routing instance inside PAN-OS (e.g., `default`).
* **Sub-interfaces:** Allows one physical interface (e.g., `ethernet1/2`) to carry multiple VLANs using **802.1Q tags** (e.g., `ethernet1/2.10` for VLAN 10).
* **Static Route Setup:** Destination: `0.0.0.0/0`, Interface: Egress port, Next-Hop: Gateway IP.

---

### **8. Security Policy Rules & Interface Profiles**
* **Rule Processing Order:** **Top-to-Bottom, First-Match**. Once a packet matches a rule, processing stops.
* **Logging Best Practice:** Enable **Log at Session End** (captures total bytes, duration, and final NAT translations).
* **Interface Management Profile:** Firewall data interfaces **block ping/HTTPS to themselves by default**. Must create an Interface Management Profile with `Ping` enabled and attach to interface.

---

### **Summary Cheat Sheet**
| Feature | Key Function | Important Exam/Lab Rule |
| :--- | :--- | :--- |
| **SP3** | Single-pass parallel scanning | Eliminates UTM multi-pass latency |
| **Planes** | Control Plane $\neq$ Data Plane | GUI load does not affect traffic |
| **Commit** | Candidate $\rightarrow$ Running | Changes take effect only after commit |
| **Inter-Zone** | Traffic between different zones | Denied by default |
| **Intra-Zone** | Traffic within same zone | Allowed by default |
| **Management Profile** | Ping/SSH/HTTPS on data ports | Must be attached to allow ping to firewall IP |
