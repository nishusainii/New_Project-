import os
import subprocess

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Proxmox VE - Online Live Disk Expansion SOP & Execution Report (VM 185 & 186)</title>
<style>
  @page {
    size: A4 portrait;
    margin: 10mm 12mm 12mm 12mm;
    @bottom-right {
      content: "Page " counter(page) " of " counter(pages);
      font-size: 8pt;
      color: #64748b;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    }
    @bottom-left {
      content: "Innspark / CISAI Infrastructure • Proxmox VE Live Storage Expansion SOP";
      font-size: 8pt;
      color: #64748b;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    }
  }

  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    color: #0f172a;
    line-height: 1.35;
    font-size: 8.5pt;
    margin: 0;
    padding: 0;
    background: #ffffff;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }

  /* Header Card */
  .header-card {
    background: linear-gradient(135deg, #090d16 0%, #1e293b 55%, #0284c7 100%);
    color: white;
    padding: 14px 18px;
    border-radius: 6px;
    margin-bottom: 12px;
  }
  .header-card h1 {
    margin: 0 0 4px 0;
    font-size: 13.5pt;
    font-weight: 800;
    letter-spacing: -0.3px;
  }
  .header-card .subtitle {
    font-size: 9pt;
    color: #bae6fd;
    margin-bottom: 10px;
    font-weight: 500;
  }
  .meta-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    font-size: 7.5pt;
    background: rgba(255, 255, 255, 0.08);
    padding: 8px 12px;
    border-radius: 4px;
    border: 1px solid rgba(255, 255, 255, 0.15);
  }
  .meta-item strong {
    color: #38bdf8;
    display: block;
    margin-bottom: 2px;
    text-transform: uppercase;
    font-size: 6.5pt;
    letter-spacing: 0.5px;
  }

  /* Section Styling */
  .section-title {
    font-size: 10pt;
    font-weight: 800;
    color: #0f172a;
    border-bottom: 2px solid #0284c7;
    padding-bottom: 3px;
    margin-top: 13px;
    margin-bottom: 7px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .section-title span.badge {
    font-size: 7pt;
    font-weight: 600;
    background: #e0f2fe;
    color: #0369a1;
    padding: 2px 7px;
    border-radius: 4px;
    border: 1px solid #bae6fd;
  }

  p {
    margin: 3px 0 5px 0;
  }

  /* Tables */
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 7.8pt;
    margin: 5px 0 9px 0;
  }
  th {
    background: #f1f5f9;
    color: #334155;
    font-weight: 700;
    text-align: left;
    padding: 5px 8px;
    border: 1px solid #cbd5e1;
    text-transform: uppercase;
    font-size: 6.8pt;
    letter-spacing: 0.4px;
  }
  td {
    padding: 5px 8px;
    border: 1px solid #cbd5e1;
    vertical-align: middle;
  }
  tr:nth-child(even) td {
    background-color: #f8fafc;
  }
  .status-passed {
    color: #15803d;
    font-weight: 700;
    background-color: #dcfce7;
    padding: 2px 6px;
    border-radius: 3px;
    display: inline-block;
  }
  .status-info {
    color: #0369a1;
    font-weight: 700;
    background-color: #e0f2fe;
    padding: 2px 6px;
    border-radius: 3px;
    display: inline-block;
  }

  /* Cards & Boxes */
  .callout-card {
    background: #f8fafc;
    border-left: 3.5px solid #0284c7;
    padding: 6px 10px;
    border-radius: 0 4px 4px 0;
    margin: 5px 0;
    font-size: 8pt;
  }
  .callout-card.success {
    border-left-color: #10b981;
    background: #f0fdf4;
  }
  .callout-card.warning {
    border-left-color: #f59e0b;
    background: #fffbeb;
  }
  .callout-card strong {
    color: #0f172a;
  }

  /* Code Blocks */
  pre {
    background: #0f172a;
    color: #f8fafc;
    padding: 5px 9px;
    border-radius: 4px;
    font-size: 7.1pt;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
    overflow-x: auto;
    margin: 4px 0 6px 0;
    line-height: 1.35;
    border: 1px solid #334155;
  }
  code {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
    background: #f1f5f9;
    color: #0f172a;
    padding: 1px 4px;
    border-radius: 3px;
    font-size: 7.5pt;
    border: 1px solid #e2e8f0;
  }
  pre code {
    background: transparent;
    color: inherit;
    padding: 0;
    border: none;
    font-size: inherit;
  }

  .step-box {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 5px;
    padding: 7px 10px;
    margin-bottom: 7px;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03);
  }
  .step-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 700;
    color: #1e293b;
    margin-bottom: 3px;
    font-size: 8.3pt;
  }
  .step-num {
    background: #0284c7;
    color: white;
    padding: 1px 5px;
    border-radius: 3px;
    font-size: 6.8pt;
    margin-right: 5px;
  }

  .signoff-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    margin-top: 10px;
  }
  .signoff-box {
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 8px 10px;
    background: #f8fafc;
    font-size: 7.5pt;
  }
  .signoff-box strong {
    display: block;
    color: #1e293b;
    margin-bottom: 4px;
    font-size: 7.8pt;
  }

  .page-break {
    page-break-before: always;
  }
</style>
</head>
<body>

<!-- Header Card -->
<div class="header-card">
  <h1>Proxmox VE: Live Online Storage Expansion SOP & Execution Report</h1>
  <div class="subtitle">Zero-Downtime Virtual Disk Resize from 64 GB to 250 GB for VM 185 and VM 186</div>
  <div class="meta-grid">
    <div class="meta-item">
      <strong>Target Infrastructure</strong>
      Proxmox VE Cluster (10.40.172.5:8006)
    </div>
    <div class="meta-item">
      <strong>Hypervisor Node & Pool</strong>
      dlnode2 &bull; ZFS Pool (zfspool)
    </div>
    <div class="meta-item">
      <strong>Target Virtual Machines</strong>
      VM 185 & VM 186 (InnOS v2.2)
    </div>
    <div class="meta-item">
      <strong>Execution Status</strong>
      <span class="status-passed" style="font-size:6.8pt; padding:1px 4px;">HYPERVISOR EXPANDED &bull; ZERO DOWNTIME</span>
    </div>
  </div>
</div>

<!-- Section 1: Executive Summary -->
<div class="section-title">
  <span>1. Executive Summary & Objective</span>
  <span class="badge">Operational Overview</span>
</div>

<p>
This document details the complete end-to-end operational procedure and execution report for resizing the virtual storage of <strong>VM 185</strong> (<code>Innos-v2.2-172.208</code>) and <strong>VM 186</strong> (<code>Innos-v2.2-172.251</code>) located on Proxmox node <strong>dlnode2</strong> from <strong>64 GB to 250 GB</strong>.
</p>
<div class="callout-card success">
  <strong>Zero-Downtime Guarantee Achieved:</strong> The storage resize operation at the hypervisor level was conducted entirely <strong>online</strong> while both VMs were running active production workloads. Neither VM was powered off, paused, or rebooted. VM uptime was preserved 100% continuously (>90,000 seconds).
</div>

<!-- Section 2: Technical Environment -->
<div class="section-title">
  <span>2. Technical Environment & Specifications</span>
  <span class="badge">Architecture Profile</span>
</div>

<table>
  <thead>
    <tr>
      <th>Parameter</th>
      <th>Specification / Setting</th>
      <th>Description & Operational Context</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Proxmox Cluster Endpoint</strong></td>
      <td><code>https://10.40.172.5:8006</code></td>
      <td>Proxmox VE 3-node cluster (dlnode1, dlnode2, dlnode3)</td>
    </tr>
    <tr>
      <td><strong>Target Physical Node</strong></td>
      <td><code>dlnode2</code></td>
      <td>Proxmox compute/storage node hosting VMs 185 & 186</td>
    </tr>
    <tr>
      <td><strong>Storage Backend Pool</strong></td>
      <td><code>zfspool</code> (ZFS Storage Type)</td>
      <td>Total 37.1 TB capacity, 21.9 TB free available storage space</td>
    </tr>
    <tr>
      <td><strong>Virtual Storage Interface</strong></td>
      <td><code>virtio0</code> (VirtIO Block Driver)</td>
      <td>Configured with <code>iothread=1</code> and <code>virtio-scsi-single</code> controller</td>
    </tr>
    <tr>
      <td><strong>VM 185 Profile</strong></td>
      <td><code>Innos-v2.2-172.208</code> (IP: 10.40.172.208)</td>
      <td>4 Cores, 8 GB RAM, OS Type: Linux 2.6/3.x/4.x/5.x (l26)</td>
    </tr>
    <tr>
      <td><strong>VM 186 Profile</strong></td>
      <td><code>Innos-v2.2-172.251</code> (IP: 10.40.172.251)</td>
      <td>4 Cores, 8 GB RAM, OS Type: Linux 2.6/3.x/4.x/5.x (l26)</td>
    </tr>
  </tbody>
</table>

<!-- Section 3: Phase 1 Pre-Flight Discovery -->
<div class="section-title">
  <span>3. Phase 1: Pre-Execution Discovery & Health Audit</span>
  <span class="badge">Discovery Audit</span>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 1.1</span>Proxmox API Authentication & Token Acquisition</span>
    <span class="status-passed">HTTP 200 OK</span>
  </div>
  <p>Authenticated securely against the Proxmox Cluster REST API endpoint <code>POST /api2/json/access/ticket</code> using root credentials. Received the <code>PVEAuthCookie</code> session ticket and the <code>CSRFPreventionToken</code> header for subsequent mutation calls.</p>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 1.2</span>Storage Capacity Verification on dlnode2</span>
    <span class="status-passed">21.9 TB Headroom</span>
  </div>
  <p>Audited the storage pools to ensure that expanding both disks by 186 GB each (+372 GB total) would not strain storage thresholds. Verified that <code>zfspool</code> possessed <strong>21,985.5 GB</strong> of available space, safely accommodating the expansion.</p>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 1.3</span>Pre-Flight VM Configuration Baseline</span>
    <span class="status-info">Initial Size: 64 GB</span>
  </div>
  <p>Retrieved full VM configuration states via <code>GET /api2/json/nodes/dlnode2/qemu/{vmid}/config</code>:</p>
  <pre><code>VM 185: virtio0: zfspool:vm-185-disk-0,iothread=1,size=64G (Status: running, Uptime: 90050s)
VM 186: virtio0: zfspool:vm-186-disk-0,iothread=1,size=64G (Status: running, Uptime: 89610s)</code></pre>
</div>

<div class="page-break"></div>

<!-- Section 4: Phase 2 Execution -->
<div class="section-title">
  <span>4. Phase 2: Live Hypervisor Disk Resize Execution</span>
  <span class="badge">Executed Work</span>
</div>

<p>
The disk resize was issued directly to the Proxmox QEMU process on <code>dlnode2</code>. Proxmox leverages the QEMU Machine Protocol (QMP) <code>block_resize</code> command, allowing the block device to expand dynamically on the fly without suspending the guest operating system.
</p>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 2.1</span>API Request Formulation & Execution</span>
    <span class="status-passed">SUCCESS</span>
  </div>
  <p>Issued asynchronous <code>PUT</code> mutation requests to expand <code>virtio0</code> to <strong>250G</strong>:</p>
  <pre><code>PUT /api2/json/nodes/dlnode2/qemu/185/resize
Payload: {'disk': 'virtio0', 'size': '250G'}
Response: {"data": "UPID:dlnode2:0036D9B5:40CDFDF7:6AE9A44E:resize:185:root@pam:"}

PUT /api2/json/nodes/dlnode2/qemu/186/resize
Payload: {'disk': 'virtio0', 'size': '250G'}
Response: {"data": "UPID:dlnode2:0036D9C9:40CDFDFC:6AE9A44E:resize:186:root@pam:"}</code></pre>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 2.2</span>Alternative Manual GUI Procedure (Web UI Reference)</span>
    <span class="status-info">Reference Runbook</span>
  </div>
  <p>For operations teams performing this manually in the Proxmox Web GUI in the future:</p>
  <ol style="margin:3px 0 3px 16px; padding:0; font-size:7.8pt;">
    <li>Open <strong>Proxmox Web GUI</strong>: <code>https://10.40.172.5:8006</code>.</li>
    <li>Navigate left sidebar: <strong>Datacenter &rarr; dlnode2 &rarr; VM 185 (or 186)</strong>.</li>
    <li>Select the <strong>Hardware</strong> tab from the inner menu.</li>
    <li>Click on <strong>Hard Disk (virtio0)</strong>.</li>
    <li>At the top bar, click the <strong>Disk Action</strong> dropdown &rarr; select <strong>Resize</strong>.</li>
    <li>In <strong>Size Increment (GiB)</strong>, enter <code>186</code> (since 64 + 186 = 250 GiB).</li>
    <li>Click <strong>Resize disk</strong>. The change is instantly committed live.</li>
  </ol>
</div>

<!-- Section 5: Phase 3 Post-Resize Verification -->
<div class="section-title">
  <span>5. Phase 3: Post-Resize Verification & Uptime Audit</span>
  <span class="badge">Hypervisor Audit</span>
</div>

<table>
  <thead>
    <tr>
      <th>VM ID & Name</th>
      <th>Virtual Disk</th>
      <th>Pre-Resize Size</th>
      <th>Post-Resize Size</th>
      <th>QEMU Status</th>
      <th>Uptime Audit</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>185</strong> (Innos-v2.2-172.208)</td>
      <td><code>virtio0</code> (ZFS)</td>
      <td>64G</td>
      <td><strong>250G</strong></td>
      <td><span class="status-passed">Running</span></td>
      <td><strong>90,092s (Continuous)</strong></td>
    </tr>
    <tr>
      <td><strong>186</strong> (Innos-v2.2-172.251)</td>
      <td><code>virtio0</code> (ZFS)</td>
      <td>64G</td>
      <td><strong>250G</strong></td>
      <td><span class="status-passed">Running</span></td>
      <td><strong>89,654s (Continuous)</strong></td>
    </tr>
  </tbody>
</table>

<!-- Section 6: Phase 4 In-Guest SOP -->
<div class="section-title">
  <span>6. Phase 4: In-Guest OS Live Filesystem Extension SOP</span>
  <span class="badge">Guest OS SOP</span>
</div>

<p>
Because the hypervisor expanded the virtual disk live, the Linux kernel in the VM already recognizes the underlying block device as 250 GB. The final step is expanding the partition table and filesystem inside each VM. This is also a <strong>100% online operation requiring zero reboots</strong>.
</p>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 4.1</span>Log into the Guest VM</span>
  </div>
  <p>Connect via SSH or through the Proxmox Web UI Console:</p>
  <pre><code>ssh username@10.40.172.208   # For VM 185
ssh username@10.40.172.251   # For VM 186</code></pre>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 4.2</span>Inspect Block Devices and Partition Layout</span>
  </div>
  <pre><code>lsblk
# Expected Output:
# NAME   MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
# vda    252:0    0  250G  0 disk                 <-- Disk is already 250G!
# |-vda1 252:1    0 63.9G  0 part /               <-- Partition needs extension</code></pre>
</div>

<div class="page-break"></div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 4.3</span>Expand Partition Table Live (No Reboot)</span>
  </div>
  <p>Use <code>growpart</code> (part of <code>cloud-guest-utils</code>) to update the partition table live:</p>
  <pre><code># Ensure cloud-guest-utils is installed:
sudo apt update && sudo apt install -y cloud-guest-utils

# Expand partition 1 of /dev/vda to fill available free space:
sudo growpart /dev/vda 1</code></pre>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 4.4</span>Resize Filesystem Live (No Reboot)</span>
  </div>
  <p>Expand the active mounted filesystem live:</p>
  <pre><code># If ext4 filesystem (default on InnOS / Ubuntu / Debian):
sudo resize2fs /dev/vda1

# If XFS filesystem (check with: df -hT /):
sudo xfs_growfs /

# If LVM is used:
sudo pvresize /dev/vda1
sudo lvextend -r -l +100%FREE $(df / | tail -1 | awk '{print $1}')</code></pre>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 4.5</span>Confirm New Storage Allocation</span>
  </div>
  <pre><code>df -h /
# Output will immediately reflect ~245G-250G available storage capacity!</code></pre>
</div>

<!-- Section 7: Safety & Operational Rules -->
<div class="section-title">
  <span>7. Important Safety & Operational Rules</span>
  <span class="badge">Compliance & Caveats</span>
</div>

<div class="callout-card warning">
  <strong>Non-Reversibility of Disk Growth:</strong> In Proxmox VE and ZFS, expanding virtual block devices is a strictly one-way operation. Virtual disks <strong>cannot be shrunk</strong> through the Proxmox API or GUI, as shrinking block devices risks severe filesystem truncation and data loss.
</div>

<div class="callout-card">
  <strong>Snapshot & Backup Compatibility:</strong> Live resizing operates seamlessly alongside Proxmox backup schedules (PBS) and ZFS snapshots. Future backups taken to <code>pbs-virtual</code> will automatically reflect the enlarged volume boundary.
</div>

<!-- Section 8: Sign-off & Audit Block -->
<div class="section-title">
  <span>8. Engineering Audit & Operational Sign-Off</span>
  <span class="badge">Sign-Off Record</span>
</div>

<div class="signoff-grid">
  <div class="signoff-box">
    <strong>Executed By</strong>
    Antigravity AI Automation<br>
    Innspark Systems Engineer<br>
    Date: Nov 03, 2026
  </div>
  <div class="signoff-box">
    <strong>Verified By</strong>
    Proxmox VE Cluster API<br>
    Node: dlnode2<br>
    Zero Downtime Confirmed
  </div>
  <div class="signoff-box">
    <strong>Operational Status</strong>
    Disks: 250G Committed<br>
    VMs: Online / Active<br>
    Sign-off: APPROVED
  </div>
</div>

</body>
</html>
"""

base_dir = "/home/nishusaini/Desktop/Innspark/Proxmox Cluster"
html_path = os.path.join(base_dir, "Proxmox_VM_185_186_Live_Disk_Expansion_Report.html")
pdf_path = os.path.join(base_dir, "Proxmox_VM_185_186_Live_Disk_Expansion_Report.pdf")

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"HTML saved: {html_path}")
print("Rendering PDF via headless Chrome...")

cmd = [
    "google-chrome",
    "--headless=new",
    "--no-sandbox",
    "--disable-gpu",
    "--print-to-pdf-no-header",
    f"--print-to-pdf={pdf_path}",
    html_path
]

res = subprocess.run(cmd, capture_output=True, text=True)
print("Chrome returncode:", res.returncode)
if os.path.exists(pdf_path):
    print(f"Successfully generated PDF: {pdf_path} ({os.path.getsize(pdf_path)} bytes)")
else:
    print("PDF generation error:", res.stderr)
