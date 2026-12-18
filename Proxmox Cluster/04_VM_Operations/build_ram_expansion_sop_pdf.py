import os
import subprocess

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Proxmox VE - Universal VM RAM Expansion SOP & Future Runbook</title>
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
      content: "Innspark / CISAI Infrastructure • Proxmox VE RAM Management SOP";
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
    background: linear-gradient(135deg, #090d16 0%, #1e293b 55%, #6366f1 100%);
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
    color: #e0e7ff;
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
    color: #a5b4fc;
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
    border-bottom: 2px solid #6366f1;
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
    background: #e0e7ff;
    color: #4338ca;
    padding: 2px 7px;
    border-radius: 4px;
    border: 1px solid #c7d2fe;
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
    color: #4338ca;
    font-weight: 700;
    background-color: #e0e7ff;
    padding: 2px 6px;
    border-radius: 3px;
    display: inline-block;
  }

  /* Cards & Boxes */
  .callout-card {
    background: #f8fafc;
    border-left: 3.5px solid #6366f1;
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
    background: #6366f1;
    color: white;
    padding: 1px 6px;
    border-radius: 3px;
    font-size: 6.8pt;
    margin-right: 5px;
  }

  .cheat-box {
    background: #090d16;
    color: #a5b4fc;
    border: 1.5px solid #6366f1;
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
  <h1>Proxmox VE: Complete VM Memory (RAM) Expansion SOP</h1>
  <div class="subtitle">Comprehensive Guide for Static Resizing, Live Online Memory Hotplug, & Ballooning Management</div>
  <div class="meta-grid">
    <div class="meta-item">
      <strong>Scope & Applicability</strong>
      Any QEMU Linux VM on Proxmox VE
    </div>
    <div class="meta-item">
      <strong>Expansion Modes</strong>
      Static (Reboot) & Live Hotplug
    </div>
    <div class="meta-item">
      <strong>Key Technologies</strong>
      ACPI Hotplug, NUMA, VirtIO Balloon
    </div>
    <div class="meta-item">
      <strong>Standard Version</strong>
      SOP-PVE-RAM-01 (Nov 2026)
    </div>
  </div>
</div>

<!-- Section 1: Memory Architecture in Proxmox -->
<div class="section-title">
  <span>1. Understanding VM Memory Allocation in Proxmox VE</span>
  <span class="badge">Architecture</span>
</div>

<p>
Memory (RAM) management in Proxmox VE operates under three distinct operational paradigms depending on configuration:
</p>

<table>
  <thead>
    <tr>
      <th style="width: 20%;">Memory Mode</th>
      <th style="width: 25%;">Downtime Requirement</th>
      <th style="width: 25%;">Prerequisites</th>
      <th style="width: 30%;">Best Used For</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Mode 1: Static RAM</strong> (Default)</td>
      <td>Requires a clean VM reboot / power-cycle</td>
      <td>None (Default standard VM configuration)</td>
      <td>Production maintenance windows; maximum stability and minimal hypervisor overhead</td>
    </tr>
    <tr>
      <td><strong>Mode 2: Live Memory Hotplug</strong></td>
      <td><strong>Zero Downtime (100% Online)</strong></td>
      <td>NUMA enabled (<code>numa: 1</code>) & Hotplug enabled in VM options</td>
      <td>Mission-critical 24/7 databases, production clusters that cannot be stopped</td>
    </tr>
    <tr>
      <td><strong>Mode 3: Dynamic Ballooning</strong></td>
      <td><strong>Zero Downtime (Dynamic Auto)</strong></td>
      <td>VirtIO Balloon driver installed in guest</td>
      <td>Multi-tenant environments with RAM overcommitment; adjusts dynamically between min/max</td>
    </tr>
  </tbody>
</table>

<!-- Section 2: Capacity Planning & Pre-Flight Checks -->
<div class="section-title">
  <span>2. Pre-Flight Host Capacity & Safety Checks</span>
  <span class="badge">Host Safety</span>
</div>

<div class="callout-card warning">
  <strong>Host Out-Of-Memory (OOM) Prevention:</strong> Never assign more RAM to VMs than the physical Proxmox host can sustain. If the host kernel runs out of memory, the Linux OOM Killer will forcefully terminate active VM processes to preserve the hypervisor.
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Check 1</span>Verify Physical Node Free RAM Before Expansion</span>
    <span class="status-info">Host CLI / GUI</span>
  </div>
  <p>In Proxmox Web GUI, click on your physical node (e.g. <code>dlnode2</code>) &rarr; <strong>Summary</strong> &rarr; check <strong>RAM usage</strong>. Or run in host terminal:</p>
  <pre><code>free -h
# Ensure at least 4 GB to 8 GB of RAM remains free on the physical node for PVE OS and ZFS ARC cache.</code></pre>
</div>

<!-- Section 3: Mode 1 Standard Static RAM Expansion -->
<div class="section-title">
  <span>3. Mode 1: Standard Static RAM Expansion (With Scheduled Reboot)</span>
  <span class="badge">Standard Method</span>
</div>

<p>
When Memory Hotplug was not enabled beforehand, changing the RAM allocates the new memory into a <strong>pending change</strong> state. The new RAM takes effect when the VM is rebooted.
</p>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 1</span>Change RAM via Proxmox Web GUI</span>
    <span class="status-info">Web Interface</span>
  </div>
  <ol style="margin:3px 0 4px 16px; padding:0; font-size:7.9pt;">
    <li>Open browser and login to Proxmox VE: <code>https://&lt;PROXMOX-IP&gt;:8006</code>.</li>
    <li>Navigate left tree: <strong>Datacenter &rarr; Node &rarr; Select Target VM</strong>.</li>
    <li>Click on the <strong>Hardware</strong> tab.</li>
    <li>Double-click on <strong>Memory</strong> (or select it and click <strong>Edit</strong> at the top).</li>
    <li>In the <strong>Memory (MiB)</strong> field, enter the desired RAM in Megabytes:
      <ul style="margin:2px 0 2px 14px; padding:0;">
        <li>8 GB = <code>8192</code> &bull; 16 GB = <code>16384</code> &bull; 32 GB = <code>32768</code> &bull; 64 GB = <code>65536</code></li>
      </ul>
    </li>
    <li>Click <strong>OK</strong>. The new value will appear in orange/pending state.</li>
  </ol>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 2</span>Or Change RAM via Proxmox Host CLI</span>
    <span class="status-info">Terminal / CLI</span>
  </div>
  <pre><code># Syntax: qm set &lt;vmid&gt; -memory &lt;MiB&gt;
qm set 185 -memory 16384          # Sets VM 185 to 16 GB RAM</code></pre>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 3</span>Apply Changes (Reboot Guest)</span>
    <span class="status-info">Maintenance Action</span>
  </div>
  <p>Inside the VM terminal, schedule a graceful reboot during a maintenance window:</p>
  <pre><code>sudo reboot
# Or from Proxmox GUI: VM -> Shutdown -> Start (Clean power cycle)</code></pre>
</div>

<div class="page-break"></div>

<!-- Section 4: Mode 2 Live Online Memory Hotplug -->
<div class="section-title">
  <span>4. Mode 2: Zero-Downtime Live Online Memory Hotplug (No Reboot)</span>
  <span class="badge">Zero Downtime</span>
</div>

<p>
To enable live RAM expansion on the fly while a VM is running active workloads, Proxmox requires <strong>NUMA</strong> and <strong>Memory Hotplug</strong> to be enabled once. After this one-time preparation, all future RAM increases are 100% online without rebooting.
</p>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 2.1</span>One-Time Prerequisite: Enable NUMA & Hotplug (Requires Initial Reboot)</span>
    <span class="status-info">Initial Setup</span>
  </div>
  <p>Perform this one-time setup on VMs you want to make hotplug-capable in the future:</p>
  <ol style="margin:3px 0 4px 16px; padding:0; font-size:7.9pt;">
    <li>In Proxmox GUI &rarr; Select VM &rarr; <strong>Hardware</strong> &rarr; Click <strong>Processors</strong> &rarr; Check <strong>Enable NUMA</strong> &rarr; OK.</li>
    <li>Click <strong>Options</strong> tab &rarr; Double-click <strong>Hotplug</strong> &rarr; Check <strong>Memory</strong> (and Disk, Network, CPU) &rarr; OK.</li>
    <li>Reboot the VM once to activate the virtual ACPI hotplug bus in the virtual hardware.</li>
  </ol>
  <pre><code># Alternatively via CLI:
qm set 185 -numa 1
qm set 185 -hotplug disk,network,cpu,memory
qm shutdown 185 && qm start 185</code></pre>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 2.2</span>Live RAM Increase (Zero Downtime / Instant)</span>
    <span class="status-passed">100% Online</span>
  </div>
  <p>Once hotplug is enabled, increase RAM directly while the VM is running active production traffic:</p>
  <pre><code># Via CLI:
qm set 185 -memory 16384          # Instantly hotplugs memory up to 16 GB!

# Or via Proxmox GUI:
# Go to Hardware -> Memory -> Edit -> Set to 16384 -> Click OK.
# Proxmox communicates via QMP 'object-add memory-backend-ram' live!</code></pre>
</div>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 2.3</span>In-Guest Auto-Online Rule (Linux Guest Kernel)</span>
    <span class="status-info">Linux Guest Check</span>
  </div>
  <p>Modern Linux kernels (Debian, Ubuntu, InnOS) automatically bring hotplugged memory online. Verify inside the guest:</p>
  <pre><code>free -h
# Output will immediately reflect 16 GB available RAM!</code></pre>
  <p><em>Troubleshooting note:</em> If the guest does not automatically online hotplugged blocks, enable the kernel auto-online rule:</p>
  <pre><code>echo 1 | sudo tee /sys/devices/system/memory/auto_online_blocks
# To persist across boots:
echo 'SUBSYSTEM=="memory", ACTION=="add", ATTR{state}="online"' | sudo tee /etc/udev/rules.d/99-hotplug-memory.rules</code></pre>
</div>

<!-- Section 5: Mode 3 Memory Ballooning -->
<div class="section-title">
  <span>5. Mode 3: Dynamic Ballooning (Elastic Memory Sharing)</span>
  <span class="badge">Elastic RAM</span>
</div>

<p>
Memory Ballooning uses the VirtIO balloon driver (<code>virtio_balloon</code>) to dynamically shrink or expand VM RAM based on host pressure, without reallocating VM definitions.
</p>

<div class="step-box">
  <div class="step-header">
    <span><span class="step-num">Step 3.1</span>Configuring Minimum & Maximum Memory</span>
    <span class="status-info">Hardware Tab</span>
  </div>
  <ol style="margin:3px 0 4px 16px; padding:0; font-size:7.9pt;">
    <li>In VM &rarr; <strong>Hardware</strong> &rarr; Double-click <strong>Memory</strong>.</li>
    <li>Set <strong>Maximum Memory</strong> (e.g. <code>16384</code> MiB / 16 GB).</li>
    <li>Check <strong>Ballooning Device</strong>.</li>
    <li>Set <strong>Minimum Memory</strong> (e.g. <code>8192</code> MiB / 8 GB).</li>
    <li>Click <strong>OK</strong>. Proxmox will dynamically assign between 8 GB and 16 GB according to load.</li>
  </ol>
</div>

<div class="page-break"></div>

<!-- Section 6: Verification & Troubleshooting -->
<div class="section-title">
  <span>6. Verification, Common Pitfalls & Troubleshooting</span>
  <span class="badge">Troubleshooting</span>
</div>

<table>
  <thead>
    <tr>
      <th style="width: 28%;">Issue / Symptom</th>
      <th style="width: 32%;">Root Cause</th>
      <th style="width: 40%;">Resolution Procedure</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>RAM value in GUI stays <strong>Orange (Pending)</strong></td>
      <td>Memory Hotplug is not enabled; the VM requires a reboot to take effect.</td>
      <td>Reboot the VM during a maintenance window (<code>sudo reboot</code>), or enable NUMA and Memory Hotplug for future changes.</td>
    </tr>
    <tr>
      <td>Hotplug error: <code>hotplug problem: no numa node</code></td>
      <td>Attempted to hotplug RAM on a VM where NUMA is disabled (<code>numa: 0</code>).</td>
      <td>Enable NUMA under VM &rarr; Hardware &rarr; Processors &rarr; check <strong>Enable NUMA</strong>. Requires one initial reboot.</td>
    </tr>
    <tr>
      <td>GUI shows increased RAM, but <code>free -h</code> inside VM shows old value</td>
      <td>Guest OS did not automatically online the new memory blocks.</td>
      <td>Run: <code>for i in /sys/devices/system/memory/memory*/state; do echo online &gt; $i 2&gt;/dev/null; done</code> inside guest.</td>
    </tr>
    <tr>
      <td>Host performance drops or VM freezes</td>
      <td>Over-allocated RAM causing physical Proxmox host to swap or invoke OOM killer.</td>
      <td>Immediately reduce VM memory or shut down non-critical VMs. Check host RAM using <code>free -h</code>.</td>
    </tr>
  </tbody>
</table>

<!-- Section 7: Future Quick Reference Cheat-Sheet -->
<div class="section-title">
  <span>7. Quick Reference Cheat-Sheet for Operations</span>
  <span class="badge">Quick Card</span>
</div>

<div class="cheat-box">
  <strong>Standard RAM Expansion (Scheduled Reboot)</strong>
  Proxmox Shell:  qm set &lt;vmid&gt; -memory &lt;MiB&gt;    (e.g., qm set 185 -memory 16384)<br>
  Guest Shell:    sudo reboot<br>
  Verification:   free -h<br><br>
  <strong>Zero-Downtime Live RAM Hotplug (No Reboot)</strong>
  Prerequisite:   qm set &lt;vmid&gt; -numa 1 -hotplug memory,cpu,disk,network (One-time reboot)<br>
  Live Expansion: qm set &lt;vmid&gt; -memory &lt;New-MiB&gt;   (Applied 100% online immediately)<br>
  Verification:   free -h &amp;&amp; cat /proc/meminfo | grep MemTotal
</div>

<!-- Section 8: Memory Sizing Standard Reference Table -->
<div class="section-title">
  <span>8. Standard Memory Allocation Reference Table</span>
  <span class="badge">Standard Sizes</span>
</div>

<table>
  <thead>
    <tr>
      <th>Target RAM Size</th>
      <th>Proxmox Value in MiB</th>
      <th>Target RAM Size</th>
      <th>Proxmox Value in MiB</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>4 GB</strong></td>
      <td><code>4096</code></td>
      <td><strong>24 GB</strong></td>
      <td><code>24576</code></td>
    </tr>
    <tr>
      <td><strong>8 GB</strong></td>
      <td><code>8192</code></td>
      <td><strong>32 GB</strong></td>
      <td><code>32768</code></td>
    </tr>
    <tr>
      <td><strong>12 GB</strong></td>
      <td><code>12288</code></td>
      <td><strong>48 GB</strong></td>
      <td><code>49152</code></td>
    </tr>
    <tr>
      <td><strong>16 GB</strong></td>
      <td><code>16384</code></td>
      <td><strong>64 GB</strong></td>
      <td><code>65536</code></td>
    </tr>
  </tbody>
</table>

<!-- Section 9: Governance & Sign-off -->
<div class="section-title">
  <span>9. Document Governance & Sign-Off</span>
  <span class="badge">Governance</span>
</div>

<table>
  <thead>
    <tr>
      <th>Author / Team</th>
      <th>Standard Designation</th>
      <th>Cluster Environment</th>
      <th>Approval Status</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Innspark Infrastructure Team</td>
      <td><code>SOP-PVE-MEMORY-MANAGEMENT-01</code></td>
      <td>Proxmox VE 8.x / 9.x (ZFS / Ceph)</td>
      <td><span class="status-passed">APPROVED FOR OPERATIONS</span></td>
    </tr>
  </tbody>
</table>

</body>
</html>
"""

base_dir = "/home/nishusaini/Desktop/Innspark/Proxmox Cluster"
html_path = os.path.join(base_dir, "Proxmox_VE_VM_RAM_Expansion_Universal_SOP.html")
pdf_path = os.path.join(base_dir, "Proxmox_VE_VM_RAM_Expansion_Universal_SOP.pdf")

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
