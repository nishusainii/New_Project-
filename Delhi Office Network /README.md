# Innspark Delhi Office - Network Infrastructure Architecture & Topology

> 🖼️ **Vector Network Topology Diagram (SVG)**: **[delhi_office_innspark_topology.svg](file:///home/nishusaini/Desktop/Innspark/Delhi%20Office%20Network%20/delhi_office_innspark_topology.svg)**  
> 🌐 **Interactive Schematic Viewer**: **[delhi_office_schematic_viewer.html](file:///home/nishusaini/Desktop/Innspark/Delhi%20Office%20Network%20/delhi_office_schematic_viewer.html)**  
> 📊 **Live Visual Dashboard**: **[index.html](file:///home/nishusaini/Desktop/Innspark/Delhi%20Office%20Network%20/index.html)**  

---

## 🏛️ Network Infrastructure Overview

This topology unifies the physical hardware layout, Dual Active WAN routing (Jio Fiber & Airtel Xstream), core switching backbone, server farm, floor-by-floor distribution, and Palo Alto Layer 3 VLAN segmentation for Innspark's Delhi Office across **`192.168.28.0/23`**.

```
                           [ Internet Cloud ]
                                   │
              ┌────────────────────┴────────────────────┐
              ▼                                         ▼
     [ Jio Fiber (WAN 1 - eth1/1) ]                   [ Airtel Xstream (WAN 2 - eth1/4) ]
              │                                         │
              └────────────────────┬────────────────────┘
                                   │
                     [ ISP / ONT / WAN Router ]
                                   │
                     [ Palo Alto PA-440 Firewall ]
                        192.168.29.2 (Gateway)
                      Layer 3 Subinterfaces: .160 - .171
                                   │  (10G SFP+ Backbone)
              [ Aruba Instant On 1830 48G Core Switch ]
                                   │
     ┌─────────────────────────────┼─────────────────────────────┐
     ▼                             ▼                             ▼
┌───────────────────────┐   ┌───────────────────────┐   ┌───────────────────────┐
│   Basement Floor      │   │ Ground Floor (Ground) │   │ 2nd Fl: Main Office   │
│ Aruba 1930 PoE Switch │   │ Aruba 1930 PoE Switch │   │ Aruba 1930 PoE Switch │
│ ├── GWN7630 AP #1     │   │ ├── GWN7630 Master AP │   │ ├── GWN7630 AP #3     │
│ │   (192.168.29.103)  │   │ │   (192.168.29.104)  │   │ │   (192.168.29.105)  │
│ ├── CCTV Cameras      │   │ ├── CCTV Cameras      │   │ ├── CCTV Cameras      │
│ │   [VLAN 163 Device] │   │ │   [VLAN 163 Device] │   │ │   [VLAN 163 Device] │
│ └── RFID Reader #1    │   │ └── RFID Readers #2/3 │   │ └── RFID Reader #4    │
│     (192.168.29.18)   │   │     (.22 Conf, .25)   │   │     (192.168.29.26)   │
│     [VLAN 163 Device] │   │     [VLAN 163 Device] │   │     [VLAN 163 Device] │
└───────────────────────┘   └───────────────────────┘   └───────────────────────┘
                                       │
              ┌────────────────────────┴
              ▼
  [ Server Network DC Farm ]
  1. Proxmox VE survivor (192.168.29.102:8006, Rack U09-U10)
  2. DSA Server (Security & Storage, Rack U16-U17)
  3. Proxmox VE pve3 / VDI Server (192.168.29.7:8006, Rack U34-U35)
  [VLAN 160 Server-zone]
```

---

## 🏷️ Palo Alto VLAN Segmentation Matrix

Configured directly on the Palo Alto PA-440 firewall (`ethernet1/7.xxx`):

| Interface | VLAN Tag | Subinterface Name | Security Zone | Purpose & Connected Endpoints |
| :--- | :---: | :--- | :--- | :--- |
| `ethernet1/7.160` | **160** | **Server-VLAN** | `Server-zone` | Proxmox VE (`.7`), DSA Server, VDI Server, IPMI (`.111`) |
| `ethernet1/7.161` | **161** | **Technical-VLAN** | `Tech_team-Zone` | Technical team laptops & SOC analyst workstations |
| `ethernet1/7.162` | **162** | **Non-Technical-VLAN** | `Non-Tech_team-Zone` | HR, Admin, Operations, and Finance office laptops |
| `ethernet1/7.163` | **163** | **Access-devices-VLAN** | `Device-Zone` | **CCTV IP cameras** & **4x RFID badge readers** (`.18`, `.22`, `.25`, `.26`) |
| `ethernet1/7.165` | **165** | **OSINT-VLAN** | `OSINT-Zone` | Isolated OSINT research network |
| `ethernet1/7.167` | **167** | **Mgmt-VLAN** | `Mgmt-Zone` | Management for PA-440, Aruba switches, GWN7630 APs |
| `ethernet1/7.168` | **168** | **Interns-VLAN** | `Inters-Zone` | Interns & trainees workstations |
| `ethernet1/7.169` | **169** | **IT-Access-VLAN** | `IT_Team-Zone` | Dedicated IT Team Administration Subnet |
| `ethernet1/7.171` | **171** | **Guest-VLAN** | `Guest-Zone` | Isolated visitor Wi-Fi network |
| - | **999** | **Native** | - | Default reserved / unused port isolation |

---

## 🏢 Floor Distribution & Hardware Allocation

### 1. Basement Floor: Infrastructure & Local Seating
- **Switch**: Aruba Instant On 1930 48G PoE+ Access Switch
- **APs**: Grandstream GWN7630 AP #1 (`192.168.29.103`, MAC `c0:74:ad:c2:f3:a0`, Uptime: 71 days)
- **Physical Security**: RFID Reader #1 (`192.168.29.18`) at Basement Server Room Entry Door `[VLAN 163]`
- **Surveillance**: Basement IP CCTV dome cameras `[VLAN 163]`

### 2. Ground Floor (Ground): SOC Team & Conference Room
- **Switch**: Aruba Instant On 1930 48G PoE+ Access Switch
- **APs**: Grandstream GWN7630 Master AP #2 (`192.168.29.104`, MAC `ec:74:d7:03:1c:74`, Master Controller)
- **Physical Security**:
  - RFID Reader #2 (`192.168.29.22`) at Conference Room Door `[VLAN 163]`
  - RFID Reader #3 (`192.168.29.25`) at SOC Room Entry Door `[VLAN 163]`
- **Surveillance**: Ground Floor CCTV dome cameras `[VLAN 163]`

### 3. 2nd Floor: Main Office
- **Switch**: Aruba Instant On 1930 48G PoE+ Access Switch
- **APs**: Grandstream GWN7630 AP #3 (`192.168.29.105`, MAC `c0:74:ad:bc:92:40`)
- **Physical Security**: RFID Reader #4 (`192.168.29.26`) at Second Floor Entry `[VLAN 163]`
- **Surveillance**: Second Floor Corridor CCTV cameras `[VLAN 163]`

---

## 🗄️ IT Room Rack Elevation (42U - Front View)

Based on the official Front Elevation layout:

| Unit (U) | Equipment Name | Type & Role | IP Address / VLAN |
| :---: | :--- | :--- | :--- |
| **U01** | **Palo Alto PA-440** | Next-Gen Security Gateway & Inter-VLAN Router | `192.168.29.2` (Dual WAN / SFP+) |
| **U02** | **Aruba Instant On 1830 48G 4SFP** | Core Distribution Switch | 10G SFP+ Backbone |
| **U03 - U04** | *Empty / Available Expansion Space* | - | - |
| **U05** | **Aruba Instant On 1930 48G PoE+** | Server Farm & PoE Access Switch | 10G SFP+ Trunk / PoE |
| **U06 - U08** | *Empty / Available Expansion Space* | - | - |
| **U09 - U10** | **Proxmox Server (survivor)** | Primary Virtualization Hypervisor (2U) | `192.168.29.102:8006` [VLAN 160] |
| **U11 - U15** | *Empty / Available Expansion Space* | - | - |
| **U16 - U17** | **DSA Server** | Security & Central Storage Server (2U) | Dual 1G/10G [VLAN 160] |
| **U18 - U33** | *Empty / Available Expansion Space* | - | - |
| **U34 - U35** | **Proxmox Server (pve3) / VDI Server** | Virtualization & Virtual Desktop Server (2U) | `192.168.29.7:8006` / RDP 3389 [VLAN 160] |
| **U36 - U42** | *Empty / Available Expansion Space* | - | - |

