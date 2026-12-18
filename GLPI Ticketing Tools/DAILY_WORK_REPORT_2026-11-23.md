# Daily Work Status Report

Date: November 23, 2026  
Engineer: Nishu Saini  
Tech ID: CISAI/827  
Department: IT Infrastructure & Systems Administration  
Project: Enterprise Asset Logistics, DCIM Automation, Server Storage & Infrastructure Maintenance  

---

## 1. Executive Summary

Today's operations covered NetBox DCIM portal rack elevation modifications and server deployments for the AIMS Faridabad facility, analysis of perimeter firewall DNS-over-HTTPS (DoH) security alerts, material dispatch documentation and security gate passes for inter-office laptop transfers, equipment custody handover for enterprise storage expansion, GLPI schema alignment for 24TB enterprise hard drives, and workstation remote desktop display server conflict resolution.

---

## 2. Key Accomplishments & Deliverables

### A. NetBox DCIM Rack Elevation Automation (Site: AIMS FBD | Rack ID: 3)
- Authenticated with NetBox production portal (10.40.172.109:8000) and modified Rack AIMS FBd.
- Unmounted and removed two (2) HPE Instant On 1930 24p switches (S/Ns: TW64LNT007 and TW5BLNV0JT) from rack elevation, freeing up slots U34 and U35.
- Provisioned and mounted three (3) new 2U enterprise servers (Dell PowerEdge R7625, Role: Compute Server) in sequential order from top to bottom between U21 and U30:
  - U29 - U30 (Position 29): Proxmox Cluster - Scaleinn-FBD -2 - 13 (Device ID: 67)
  - U27 - U28 (Position 27): Proxmox Cluster - Scaleinn-FBD -2 - 14 (Device ID: 68)
  - U25 - U26 (Position 25): Proxmox Cluster - Scaleinn-FBD -2 - 15 (Device ID: 69)
- Audited the updated visual rack elevation to confirm exact alignment with physical datacenter layout.

### B. Perimeter Firewall Security Alert Analysis (FW-01 / Delhi Network)
- Investigated high-frequency security warning regarding blocked DNS-over-HTTPS (DoH) attempts (130 blocked connections within 10 minutes from source IP 10.40.118.89).
- Documented technical cause: client browser or application attempting to bypass internal corporate DNS filtering by encapsulating DNS requests over HTTPS (port 443) to public resolvers.
- Defined remediation protocol: identify device via DHCP/ARP tables and disable Secure DNS / DoH in browser security settings to restore compliance with corporate gateway filtering.

### C. Inter-Office IT Asset Dispatch & Gate Pass Generation (Faridabad Facility)
- Prepared Material Outward Dispatch Challan (INN/DEL/DC/2026-11/048) and Outward Security Gate Pass (GP-OUT-DEL-2026-0891) for transferring eight (8) enterprise laptops and matching OEM power adapters to the Innspark Faridabad facility.
- Managed requisition coordination with Mrs. Amaritha (HR) and secured infrastructure sign-off via Jaydeep and Akshay (CISAI Infrastructure).
- Executed pre-dispatch QA: display panel diagnostics, battery capacity verification (>80%), keyboard response testing, and OS baseline validation.
- Reconciled GLPI inventory records: updated asset lifecycle status from 'In Stock' to 'In Transit' (Destination: Faridabad Office).

### D. Critical Hardware Custody Handover & Gate Pass (Abhijith NP)
- Issued Material Handover Challan (INN/DEL/HC/2026-11/049) and Security Gate Pass (GP-OUT-DEL-2026-0892) transferring four (4) enterprise hard drives to Abhijith NP for onsite server deployment.
- Inspected and packed all four drives in anti-static ESD bags with protective foam casing.
- Assigned primary asset custody to Abhijith NP in GLPI Asset Management, transitioning lifecycle state from 'In Stock' to 'In Use / Deployed'.

### E. Enterprise Hard Drive Cataloging & GLPI Schema Alignment (HardDrive.csv)
- Transcribed and validated specifications for four (4) 24TB enterprise SATA drives from physical drive labels (Western Digital Ultrastar DC HC580 24TB, Model: WUH722424ALE6L4, P/N: 0F62796, S/Ns: 65G2LRAK, 65G2N32K, 65G2NKRK, 65G2M5ZK).
- Formatted HardDrive.csv matching the ten (10) exact fields of the GLPI 'New Item - Hard Drive' web form (Name, Make, Model, Serial, Healthy, Warranty Dates, Health Alert, Status, Comments).
- Upgraded web_import_assets.py automation script to parse exact GLPI UI field labels alongside snake_case keys.
- Purged legacy and duplicate files (hard_drives.csv and hard drive.csv), maintaining HardDrive.csv as the single authoritative data sheet.

### F. Workstation Remote Desktop & XRDP Conflict Resolution (Host: 192.168.28.108)
- Diagnosed 4-minute screen freeze and input unresponsiveness on Ubuntu workstation 192.168.28.108.
- Resolved D-Bus and Mutter session collision caused by XRDP running concurrently with an active local console session (temp on seat0 tty2).
- Disabled and stopped XRDP service (xrdp and xrdp-sesman) to release port 3389.
- Activated native GNOME Remote Desktop (Screen Sharing / mirror primary display) directly on port 3389.
- Configured RDP credentials (Username: temp, Password: Admin@123@) via grdctl and deployed an optimized Remmina profile (ubuntu_desktop_28_108.remmina) configured with NLA authentication and TLS error bypass.
- Terminated lingering background SSH diagnostic tasks to ensure zero active background processes.

### G. Proxmox VE Storage Diagnostic Runbook (zfsraid2 on dlnode8)
- Formulated technical troubleshooting steps to resolve the question mark (?) status on ZFS storage zfsraid2 on Proxmox node dlnode8.
- Provided standard operational commands covering pool health audit (zpool status), forced pool re-import (zpool import -f zfsraid2), dataset mounting (zfs mount -a), physical drive detection (lsblk, /dev/disk/by-id), and Proxmox service daemon reload (pvestatd, pvedaemon).

---

## 3. Inventory & System Records Status

- NetBox DCIM: Rack AIMS FBd updated with 3 new Dell R7625 servers (U25 to U30); HPE switches unmounted.
- GLPI Computers Module: 8 laptop records updated to 'In Transit' (Faridabad Facility).
- GLPI Hard Drives Module: 4 Western Digital 24TB enterprise hard drives cataloged in HardDrive.csv and assigned to Abhijith NP.
- Remmina Profiles: ubuntu_desktop_28_108.remmina verified and operational.
- Repository Integrity: Cleaned up duplicate CSV files, retaining HardDrive.csv, computers.csv, and peripherals.csv.
