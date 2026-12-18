# Innspark Solutions | Network Switch Inventory & Firmware Audit Report

**Date:** 07 November 2026  
**Auditor:** Nishu Saini (IT & Network Support Engineer)  
**Methodology:** Custom Multi-Threaded Python TCP Socket & HTTP Banner Probing (Zero Nmap Usage)  
**Scope:** Delhi Office Network (192.168.28.0/23 & 10.40.108.0/22 Infrastructure)  

---

## 1. Executive Summary

A comprehensive, non-intrusive scan of the local and management network was conducted without using the Nmap utility. Three physical enterprise network switches were discovered actively operating on the network:

1. **HPE Core Distribution Switch (192.168.29.5):** Aruba Instant On 1830 48G 4SFP (SKU: JL814A)
2. **Distribution-Switch1 (10.40.108.11):** HPE Networking Instant On 1930 48p PoE+ 370W (SKU: JL686B)
3. **Distribution-Switch2 (10.40.108.12):** HPE Networking Instant On 1930 48p PoE+ 370W (SKU: JL686B)

All three switches have **newer official firmware versions available** from HPE Aruba Networking, with the Core Switch running a substantially older firmware branch (`2.5.0.0`) that is strongly recommended for upgrade.

---

## 2. Switch Inventory & Firmware Comparison Matrix

| Switch Name | IP Address | Model Description | Product SKU | Serial Number | Current Firmware | Latest Available Firmware | Upgrade Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **HPE Core Distribution Switch** | `192.168.29.5` | Aruba Instant On 1830 48G 4SFP | **JL814A** | `VN20KYF0NR` | **InstantOn_1830_2.5.0.0** (Build 48, Linux 4.4.120) | **InstantOn_1830_3.4.0.6** | **Update Recommended** (Major Jump) |
| **Distribution-Switch1** | `10.40.108.11` | HPE Networking Instant On 1930 48p PoE+ 4p SFP+ 370W | **JL686B** | `TW5ALNY01W` | **InstantOn_1930_3.3.0.0** (Build 9) | **InstantOn_1930_3.4.0.6** | **Update Available** (Minor Jump) |
| **Distribution-Switch2** | `10.40.108.12` | HPE Networking Instant On 1930 48p PoE+ 4p SFP+ 370W | **JL686B** | `TW5ALNY00S` | **InstantOn_1930_3.3.0.0** (Build 9) | **InstantOn_1930_3.4.0.6** | **Update Available** (Minor Jump) |

---

## 3. Detailed Hardware & Firmware Breakdown

### Switch 1: HPE Core Distribution Switch (Office Core)
- **Management IP:** `192.168.29.5`
- **MAC Address:** `a4:0e:75:4a:0d:40`
- **Model:** Aruba Instant On 1830 48G 4SFP Switch
- **Part Number (SKU):** `JL814A`
- **Serial Number:** `VN20KYF0NR`
- **System Description (`sysDescr`):**  
  `Aruba Instant On 1830 48G 4SFP Switch JL814A, InstantOn_1830_2.5.0.0 (48), Linux 4.4.120, U-Boot 2013.01 (V1.0.0.17)`
- **Open Management Ports:** 80 (HTTP redirect), 443 (HTTPS Web GUI)
- **Current Firmware Version:** `InstantOn_1830_2.5.0.0` (Build 48)
- **Latest Available Version:** `InstantOn_1830_3.4.0.6`
- **Download Package:** `InstantOn_1830_3.4.0.6.zip`
- **Firmware Status:** **Outdated.** Currently running on legacy release branch 2.5.0. Upgrading brings critical CVE patches, improved UI responsiveness, and enhanced link stability.

---

### Switch 2: Distribution-Switch1 (Core Cluster Switch A)
- **Management IP:** `10.40.108.11`
- **Model:** HPE Networking Instant On 1930 48p Gigabit Class 4 PoE 4p SFP+ 370W Switch
- **Part Number (SKU):** `JL686B` (Hardware Revision B)
- **Serial Number:** `TW5ALNY01W`
- **System Description (`sysDescr`):**  
  `HPE Networking Instant On Switch 48p Gigabit CL4 PoE 4p SFP+ 370W 1930 JL686B, InstantOn_1930_3.3.0.0 (9)`
- **Open Management Ports:** 80 (HTTP redirect), 443 (HTTPS Web GUI)
- **Current Firmware Version:** `InstantOn_1930_3.3.0.0` (Build 9)
- **Latest Available Version:** `InstantOn_1930_3.4.0.6`
- **Download Package:** `InstantOn_1930_3.4.0.6.zip`
- **Firmware Status:** **Stable, Update Available.** Upgrade introduces Application Layer Gateway (ALG) control, bulk PoE power-cycling controls, and offline settings modifications.

---

### Switch 3: Distribution-Switch2 (Core Cluster Switch B)
- **Management IP:** `10.40.108.12`
- **Model:** HPE Networking Instant On 1930 48p Gigabit Class 4 PoE 4p SFP+ 370W Switch
- **Part Number (SKU):** `JL686B` (Hardware Revision B)
- **Serial Number:** `TW5ALNY00S`
- **System Description (`sysDescr`):**  
  `HPE Networking Instant On Switch 48p Gigabit CL4 PoE 4p SFP+ 370W 1930 JL686B, InstantOn_1930_3.3.0.0 (9)`
- **Open Management Ports:** 80 (HTTP redirect), 443 (HTTPS Web GUI)
- **Current Firmware Version:** `InstantOn_1930_3.3.0.0` (Build 9)
- **Latest Available Version:** `InstantOn_1930_3.4.0.6`
- **Download Package:** `InstantOn_1930_3.4.0.6.zip`
- **Firmware Status:** **Stable, Update Available.** Mirrors Distribution-Switch1; should be updated in lockstep.

---

## 4. Key Highlights in the New Firmware (Version 3.4.0.6)

1. **Application Layer Gateway (ALG) Controls:**
   - Granular protocol handling options for SIP, RTSP, FTP, TFTP, and H.323.
2. **Bulk PoE Client Management:**
   - Added dashboard feature to bulk power-cycle PoE endpoints (IP phones, Access Points) without rebooting the switch.
3. **Application Classification Engine:**
   - Improved traffic classification accuracy for corporate and cloud services.
4. **Security & Vulnerability Fixes:**
   - Patches vulnerabilities identified in GoAhead web server and Linux kernel modules present in older branches.
5. **Local Mode Resiliency:**
   - Improved offline local management web interface stability.

---

## 5. Upgrade Procedure & Safety Checklist

### Step 1: Pre-Upgrade Preparation
1. Backup configuration file from Web UI:
   - Navigate to: **Maintenance** > **Backup and Update** > **Save Configuration to HTTP**.
2. Download official firmware images directly from the [Aruba Instant On Software Portal](https://community.arubainstanton.com/):
   - Package for 1830: `InstantOn_1830_3.4.0.6.zip`
   - Package for 1930: `InstantOn_1930_3.4.0.6.zip`
3. Extract the `.swi` image file from the `.zip` archive.

### Step 2: Uploading Firmware via Web GUI
1. Log into the switch Web GUI (`https://192.168.29.5/` or `https://10.40.108.11/`).
2. Go to: **Maintenance** > **Backup and Update** > **Update Code via HTTP**.
3. Select the extracted `.swi` file and click **Apply**.
4. Allow the upload and flash write process to complete (approx. 3–5 minutes). **Do NOT interrupt power or disconnect the network during flashing.**

### Step 3: Activation & Verification
1. Set the newly written image as the active boot image.
2. Schedule a reboot during non-business hours (downtime approx. 2–3 minutes per switch).
3. Verify post-boot status: check port links, VLAN trunking, and confirm firmware displays `3.4.0.6`.
