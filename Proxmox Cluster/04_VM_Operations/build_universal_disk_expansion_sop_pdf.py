import os
import subprocess

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Proxmox VE - Universal Zero-Downtime VM Disk Expansion SOP</title>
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
      content: "Innspark / CISAI Infrastructure • Proxmox VE Universal Storage Expansion SOP";
      font-size: 8pt;
      color: #64748b;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    }
  }

  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    color: #0f172a;
    line-height: 1.38;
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
  .callout-card.danger {
    border-left-color: #ef4444;
    background: #fef2f2;
  }
  .callout-card strong {
    color: #0f172a;
  }

  /* Code Blocks */
  pre {
    background: #0f172a;
    color: #f8fafc;
    padding: 6px 10px;
    border-radius: 4px;
    font-size: 7.2pt;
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
    padding: 8px 11px;
    margin-bottom: 8px;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03);
  }
  .step-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 700;
    color: #1e293b;
    margin-bottom: 4px;
    font-size: 8.4pt;
  }
  .step-num {
    background: #0284c7;
    color: white;
    padding: 1px 6px;
    border-radius: 3px;
    font-size: 6.8pt;
    margin-right: 5px;
  }

  .cheat-box {
    background: #090d16;
    color: #38bdf8;
    border: 1.5px solid #0284c7;
    border-radius: 6px;
    padding: 10px 14px;
    margin-top: 8px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 7.5pt;
    line-height: 1.45;
  }
  .cheat-box strong {
    color: #ffffff;
    display: block;
    margin-bottom: 5px;
    font-size: 8.2pt;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .page-break {
    page-break-before: always;
  }
</style>
</head>
<body>

<!-- Header Card -->
<div class="header-card">
  <h1>Proxmox VE: Complete Zero-Downtime VM Disk Expansion SOP</h1>
  <div class="subtitle">Universal Step-by-Step Runbook for Online Storage Resizing Without Reboots or Interruption</div>
  <div class="meta-grid">
    <div class="meta-item">
      <strong>Scope & Applicability</strong>
      Any QEMU Linux VM on Proxmox VE
    </div>
    <div class="meta-item">
      <strong>Supported Interfaces</strong>
      VirtIO (vda), SCSI (sda), SATA
    </div>
    <div class="meta-item">
      <strong>Operational Impact</strong>
      100% Online &bull; Zero Downtime
    </div>
    <div class="meta-item">
      <strong>Standard Version</strong>
      SOP-PVE-STRG-02 (Nov 2026)
    </div>
  </div>
</div>

<!-- Section 1: Overview & Architecture -->
<div class="section-title">
  <span>1. Architectural Overview: How Live Disk Resizing Works</span>
  <span class="badge">Architecture</span>
</div>

<p>
Expanding a virtual machine's disk in Proxmox VE without turning off or rebooting the VM requires two distinct stages:
</p>
<ol style="margin:4px 0 6px 18px; padding:0; font-size:8pt;">
  <li><strong>Stage 1 (Hypervisor Level):</strong> The physical block device boundary is enlarged in the storage pool (ZFS, Ceph, LVM-Thin, or NFS) and communicated to the live running QEMU process via QEMU Machine Protocol (QMP <code>block_resize</code>).</li>
  <li><strong>Stage 2 (Guest OS Level):</strong> The Linux kernel inside the VM detects that <code>/dev/vda</code> has grown. You expand the partition table (<code>growpart</code>) and enlarge the active filesystem (<code>resize2fs</code> / <code>xfs_growfs</code>) while it remains mounted.</li>
</ol>

<div class="callout-card success">
  <strong>Zero Downtime Principle:</strong> Both stages can be completed in under 60 seconds with <strong>zero downtime, zero reboot, and no service restarts</strong>.
</div>

<!-- Section 2: Stage 1 Hypervisor -->
<div class="section-title">
  <span>2. Stage 1: Expand Virtual Disk in Proxmox (Choose Method A or B)</span>
  <span class="badge">Hypervisor Layer</span>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Method A</span>Proxmox Web GUI Procedure (Recommended for Operators)</span>
    <span class="status-info">Web Interface</span>
  </div>
  <ol style="margin:3px 0 4px 16px; padding:0; font-size:7.9pt;">
    <li>Open browser and login to Proxmox VE: <code>https://&lt;PROXMOX-IP&gt;:8006</code>.</li>
    <li>In the left tree view, expand <strong>Datacenter &rarr; &lt;Node-Name&gt; &rarr; Select your VM</strong> (e.g. <code>dlnode2</code> &rarr; <code>185</code>).</li>
    <li>In the VM's sub-menu, click on <strong>Hardware</strong>.</li>
    <li>Select your target disk (e.g., <strong>Hard Disk (virtio0)</strong> or <strong>Hard Disk (scsi0)</strong>).</li>
    <li>At the top toolbar of the Hardware tab, click the <strong>Disk Action</strong> dropdown button.</li>
    <li>Select <strong>Resize</strong> from the dropdown list.</li>
    <li>In the <strong>Size Increment (GiB)</strong> field, enter the number of GiB you want to <strong>add</strong>:
      <ul style="margin:2px 0 2px 14px; padding:0;">
        <li><em>Example:</em> If current size is 64 GB and target is 250 GB, enter: <code>186</code> (64 + 186 = 250 GB).</li>
        <li><em>Example:</em> If you simply want to add 50 GB more, enter: <code>50</code>.</li>
      </ul>
    </li>
    <li>Click <strong>Resize disk</strong>. The virtual disk immediately expands live.</li>
  </ol>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Method B</span>Proxmox Host CLI / SSH Command</span>
    <span class="status-info">Terminal / CLI</span>
  </div>
  <p>Run directly on the Proxmox physical host terminal:</p>
  <pre><code># Syntax: qm resize &lt;vmid&gt; &lt;disk-name&gt; &lt;new-total-size&gt; OR +&lt;increment&gt;
qm resize 185 virtio0 250G       # Sets total size directly to 250 GB
qm resize 185 virtio0 +50G       # Adds 50 GB to the existing size</code></pre>
</div>

<div class="page-break"></div>

<!-- Section 3: Stage 2 Guest OS -->
<div class="section-title">
  <span>3. Stage 2: Expand Partition & Filesystem Inside the VM (Step-by-Step)</span>
  <span class="badge">Guest OS Layer</span>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 1</span>Log in to the VM and Identify Partition Layout</span>
    <span class="status-info">Inspection</span>
  </div>
  <p>SSH into the VM or open the Proxmox Web Console, then run:</p>
  <pre><code>lsblk</code></pre>
  <p><strong>Examine the output carefully:</strong></p>
  <pre><code>NAME   MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
vda    252:0    0  250G  0 disk                 <-- The disk is already 250G!
|-vda1 252:1    0    1M  0 part                 <-- Partition 1 (BIOS Boot)
`-vda2 252:2    0   64G  0 part /               <-- Partition 2 is Root (/)!</code></pre>
  <div class="callout-card warning">
    <strong>Crucial Check:</strong> Look at the <code>MOUNTPOINTS</code> column for <code>/</code>. In the example above, the root filesystem is on <strong><code>vda2</code></strong> (partition number <strong>2</strong>), NOT <code>vda1</code>.
  </div>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 2</span>Expand the Partition Table with growpart</span>
    <span class="status-info">Partition Growth</span>
  </div>
  <p>Install the utility if missing:</p>
  <pre><code>sudo apt update && sudo apt install -y cloud-guest-utils</code></pre>
  <p>Run <code>growpart</code> with the disk name and partition number separated by a space:</p>
  <pre><code># Syntax: sudo growpart /dev/&lt;disk&gt; &lt;partition-number&gt;
sudo growpart /dev/vda 2</code></pre>
  <div class="callout-card danger">
    <strong>Common Mistake:</strong> Do NOT run <code>sudo growpart /dev/vda2</code> or <code>sudo growpart /dev/vda1</code> without a space. You must type a space between <code>/dev/vda</code> and <code>2</code>.
  </div>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 3</span>Expand the Filesystem Live (No Reboot)</span>
    <span class="status-info">Filesystem Resize</span>
  </div>
  <p>Identify your filesystem type by running:</p>
  <pre><code>df -hT /</code></pre>
  
  <p><strong>Apply the corresponding command based on the Type column:</strong></p>
  <ul style="margin:2px 0 4px 16px; padding:0; font-size:7.9pt;">
    <li><strong>For `ext4` or `ext3` (Standard Linux / Ubuntu / InnOS / Debian):</strong>
      <pre><code>sudo resize2fs /dev/vda2</code></pre>
    </li>
    <li><strong>For `xfs` (RHEL / Rocky / AlmaLinux / CentOS):</strong>
      <pre><code>sudo xfs_growfs /</code></pre>
    </li>
    <li><strong>For LVM (Logical Volume Manager):</strong>
      <pre><code>sudo pvresize /dev/vda2
sudo lvextend -r -l +100%FREE $(df / | tail -1 | awk '{print $1}')</code></pre>
    </li>
  </ul>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 4</span>Verify the New Available Storage</span>
    <span class="status-passed">Verification</span>
  </div>
  <pre><code>df -h /
# The output will now immediately reflect the expanded storage (e.g. 245G available).</code></pre>
</div>

<div class="page-break"></div>

<!-- Section 4: Common Pitfalls & Troubleshooting -->
<div class="section-title">
  <span>4. Common Troubleshooting Scenarios & Pitfalls</span>
  <span class="badge">Troubleshooting</span>
</div>

<table>
  <thead>
    <tr>
      <th style="width: 28%;">Error / Symptom</th>
      <th style="width: 32%;">Root Cause</th>
      <th style="width: 40%;">Resolution Procedure</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>must supply partition-number</code></td>
      <td>Ran <code>growpart /dev/vda2</code> as a single path without space.</td>
      <td>Add a space between the device and partition number: <code>sudo growpart /dev/vda 2</code>.</td>
    </tr>
    <tr>
      <td><code>NOCHANGE: partition 1 is size ... it cannot be grown</code></td>
      <td>Targeted the wrong partition (e.g. partition 1 which is BIOS boot or EFI).</td>
      <td>Run <code>lsblk</code> to verify which partition is mounted on <code>/</code> (usually partition 2 or 3) and target that partition.</td>
    </tr>
    <tr>
      <td><code>GPT: Primary header thinks size is X, but disk is Y</code></td>
      <td>The GPT backup header at the end of the disk was not relocated yet.</td>
      <td><code>growpart</code> usually auto-fixes this. If not, fix manually via: <code>sudo sgdisk -e /dev/vda</code>.</td>
    </tr>
    <tr>
      <td>Disk shrink requested</td>
      <td>Shrinking virtual disks is not supported by Proxmox API or GUI.</td>
      <td><strong>Do not shrink disks.</strong> Expanding is irreversible. Never specify a size smaller than current allocation.</td>
    </tr>
  </tbody>
</table>

<!-- Section 5: Future Quick Cheat-Sheet -->
<div class="section-title">
  <span>5. Quick Copy-Paste Reference Cheat-Sheet</span>
  <span class="badge">Quick Card</span>
</div>

<p>Whenever you need to expand any Linux VM in the future, follow this quick reference:</p>

<div class="cheat-box">
  <strong>Step 1: Hypervisor (Proxmox GUI or Host Shell)</strong>
  GUI: Proxmox &rarr; VM &rarr; Hardware &rarr; Disk &rarr; Disk Action &rarr; Resize &rarr; Enter Increment GiB<br>
  CLI: qm resize &lt;vmid&gt; virtio0 +&lt;GiB-to-add&gt;G<br><br>
  <strong>Step 2: Inside the Guest VM Terminal</strong>
  lsblk                               # Identify root partition number (e.g. vda2 -> 2)<br>
  sudo growpart /dev/vda 2            # Notice the space before 2!<br>
  sudo resize2fs /dev/vda2            # For ext4 (or 'sudo xfs_growfs /' for XFS)<br>
  df -h /                             # Confirm new size
</div>

<!-- Section 6: Governance & Sign-off -->
<div class="section-title">
  <span>6. Document Governance</span>
  <span class="badge">Standard Compliance</span>
</div>

<table>
  <thead>
    <tr>
      <th>Author / Team</th>
      <th>Standard Designation</th>
      <th>Cluster Environment</th>
      <th>Review Cycle</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Innspark Infrastructure Team</td>
      <td><code>SOP-PVE-ZERO-DOWNTIME-DISK-RESIZE</code></td>
      <td>Proxmox VE 8.x / 9.x (ZFS / Ceph)</td>
      <td>Annual / Cluster Upgrade</td>
    </tr>
  </tbody>
</table>

</body>
</html>
"""

base_dir = "/home/nishusaini/Desktop/Innspark/Proxmox Cluster"
html_path = os.path.join(base_dir, "Proxmox_VE_VM_Disk_Expansion_Zero_Downtime_Universal_SOP.html")
pdf_path = os.path.join(base_dir, "Proxmox_VE_VM_Disk_Expansion_Zero_Downtime_Universal_SOP.pdf")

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
