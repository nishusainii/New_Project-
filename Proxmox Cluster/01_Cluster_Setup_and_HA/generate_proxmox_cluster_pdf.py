import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#718096"))

        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(45, 11 * inch - 30, "FARIDABAD DATACENTER: 3-NODE PROXMOX VE CLUSTER & ZFS RAIDZ2 GUIDE")
            self.drawRightString(8.5 * inch - 45, 11 * inch - 30, "GIGABYTE EPYC SERVERS: dlnode7, dlnode8, dlnode9")
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.5)
            self.line(45, 11 * inch - 34, 8.5 * inch - 45, 11 * inch - 34)

        # Footer (all pages)
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.5)
        self.line(45, 36, 8.5 * inch - 45, 36)
        
        self.setFont("Helvetica", 8)
        self.drawString(45, 25, "Innspark Solutions | Proxmox Operations | Lead Engineer: Nishu Saini (with Vipin Venu)")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 45, 25, page_str)
        self.restoreState()

def build_pdf(filename):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=45,
        rightMargin=45,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    
    PRIMARY = colors.HexColor("#1A365D")      # Deep Navy
    SECONDARY = colors.HexColor("#2B6CB0")    # Proxmox / Cobalt Blue
    ACCENT_RED = colors.HexColor("#C53030")   # Warning Red
    DARK_TEXT = colors.HexColor("#2D3748")    # Charcoal body text
    MUTED_TEXT = colors.HexColor("#4A5568")   # Gray subtext
    BG_LIGHT = colors.HexColor("#F7FAFC")     # Soft background
    CODE_BG = colors.HexColor("#1A202C")      # Dark console background
    BORDER_COLOR = colors.HexColor("#CBD5E0")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=14.5,
        leading=17.5,
        textColor=PRIMARY,
        spaceAfter=2
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=MUTED_TEXT,
        spaceAfter=4
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=12,
        textColor=PRIMARY,
        spaceBefore=5,
        spaceAfter=2.5,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        fontName='Helvetica',
        fontSize=7.4,
        leading=10.2,
        textColor=DARK_TEXT,
        spaceAfter=2
    )

    callout_style = ParagraphStyle(
        'CalloutText',
        parent=body_style,
        fontSize=7,
        leading=9.5,
        textColor=DARK_TEXT
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        fontName='Courier',
        fontSize=6.5,
        leading=8.6,
        textColor=colors.HexColor("#E2E8F0"),
        spaceBefore=1,
        spaceAfter=1
    )

    table_cell = ParagraphStyle(
        'TableCell',
        fontName='Helvetica',
        fontSize=6.8,
        leading=9.2,
        textColor=DARK_TEXT
    )

    table_header = ParagraphStyle(
        'TableHeader',
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=9.5,
        textColor=colors.white
    )

    story = []

    # ==================== PAGE 1 ====================
    story.append(Paragraph("PROXMOX VE 3-NODE CLUSTER & ZFS RAIDZ2 DEPLOYMENT RUNBOOK", title_style))
    story.append(Paragraph("<b>Target Site:</b> Faridabad Datacenter &nbsp;|&nbsp; <b>Deployment Date:</b> November 19, 2026 &nbsp;|&nbsp; <b>Lead:</b> Nishu Saini &nbsp;|&nbsp; <b>Site Coordinator:</b> Vipin Venu", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=PRIMARY, spaceAfter=4))

    story.append(Paragraph("<b>Verified Hardware Overview:</b> Deploys a high-throughput 3-node Proxmox VE 8.x cluster across 3 enterprise GIGABYTE AMD EPYC dual-socket servers (<b>dlnode7</b>, <b>dlnode8</b>, <b>dlnode9</b>). Each node has <b>2x Micron SSDs (ZFS RAID1 OS boot)</b>, <b>10x 16TB/20TB Enterprise HDDs (ZFS RAIDZ2 storage)</b>, and <b>Intel X710/X520 10G SFP+ NICs</b> acting as the unified management and storage replication interface on <code>10.40.172.0/23</code>.", body_style))

    # Section 1: Exact Physical Hardware & Network Matrix
    story.append(Paragraph("1. Exact Physical Hardware Specifications & Network Addressing", h1_style))
    matrix_data = [
        [Paragraph("<b>Node / Hostname</b>", table_header),
         Paragraph("<b>Server Model & S/N</b>", table_header),
         Paragraph("<b>CPU & RAM Specs</b>", table_header),
         Paragraph("<b>10G SFP+ Card & MAC</b>", table_header),
         Paragraph("<b>Storage Drives</b>", table_header),
         Paragraph("<b>IP (vmbr0) & BMC</b>", table_header)],
        
        [Paragraph("<b>dlnode7</b>", table_cell),
         Paragraph("GIGABYTE R283-Z90<br/>S/N: HN6001912A0001", table_cell),
         Paragraph("2x AMD EPYC 9004 (64T)<br/>384GB DDR5 (Kingston)", table_cell),
         Paragraph("Intel X710 Dual 10G SFP+<br/>MAC: f8:f2:1e:c2:9f:b0", table_cell),
         Paragraph("OS: 2x 480G Micron 5400<br/>Data: 10x 16TB Seagate", table_cell),
         Paragraph("PVE: <b>10.40.172.13/23</b><br/>BMC: <b>10.40.178.13/23</b>", table_cell)],

        [Paragraph("<b>dlnode8</b>", table_cell),
         Paragraph("GIGABYTE R282-Z90<br/>S/N: GNGCNH221A0015", table_cell),
         Paragraph("2x AMD EPYC 7003 (256T)<br/>768GB DDR4 (Micron)", table_cell),
         Paragraph("Intel X710 Dual 10G SFP+<br/>MAC: d4:f5:ef:9a:55:50", table_cell),
         Paragraph("OS: 2x 480G Micron 5300<br/>Data: 10x 20TB WD DC", table_cell),
         Paragraph("PVE: <b>10.40.172.14/23</b><br/>BMC: <b>10.40.178.14/23</b>", table_cell)],

        [Paragraph("<b>dlnode9</b>", table_cell),
         Paragraph("GIGABYTE R282-Z90<br/>S/N: GNGCNH221A0029", table_cell),
         Paragraph("2x AMD EPYC 7763 (256T)<br/>640GB DDR4 (Micron)", table_cell),
         Paragraph("Intel X520 Dual 10G SFP+<br/>MAC: a0:36:9f:95:2b:8c", table_cell),
         Paragraph("OS: 2x 480G Micron 5300<br/>Data: 10x WD/Seagate", table_cell),
         Paragraph("PVE: <b>10.40.172.15/23</b><br/>BMC: <b>10.40.178.15/23</b>", table_cell)]
    ]

    t_matrix = Table(matrix_data, colWidths=[55, 95, 105, 100, 95, 72])
    t_matrix.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    story.append(t_matrix)
    story.append(Spacer(1, 3))

    # Section 2: Storage Architecture (OS Boot vs Data Pool)
    story.append(Paragraph("2. Storage Architecture: Dual SSD Boot Mirror & 10-Disk RAIDZ2 Data Pool", h1_style))
    story.append(Paragraph("• <b>Proxmox OS Boot (ZFS RAID1):</b> Install Proxmox VE onto the <b>2x Micron 480GB SATA SSDs</b> in ZFS Mirror. This isolates host root filesystem from data I/O.<br/>"
                           "• <b>Storage Controller Mode (CRITICAL):</b> The servers have Broadcom MegaRAID SAS39xx and Adaptec SmartRAID 3254. <u>You MUST enable HBA / JBOD / Pass-through mode</u> in the RAID controller BIOS so ZFS directly detects individual drives.<br/>"
                           "• <b>ZFS RAIDZ2 Pool (Double Parity):</b> Pool <code>zfspool</code> is built across the <b>10x 16TB / 20TB HDDs</b>. Yields ~128TB–160TB usable storage per node with 2-drive failure tolerance.", body_style))
    story.append(Spacer(1, 3))

    # Section 3: Hostname Resolution
    story.append(Paragraph("3. Local Hostname Resolution Mapping (/etc/hosts)", h1_style))
    hosts_code = """cat << 'EOF' > /etc/hosts
127.0.0.1 localhost.localdomain localhost

# 10G SFP+ Unified Management & Cluster Network (/23)
10.40.172.13 dlnode7.pve dlnode7
10.40.172.14 dlnode8.pve dlnode8
10.40.172.15 dlnode9.pve dlnode9

# GIGABYTE Server Management (GSM / BMC) Interfaces (/23)
10.40.178.13 dlnode7-bmc
10.40.178.14 dlnode8-bmc
10.40.178.15 dlnode9-bmc
EOF"""

    t_hosts = Table([[Paragraph(hosts_code.replace('\n', '<br/>'), code_style)]], colWidths=[522])
    t_hosts.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), CODE_BG),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_hosts)

    # Force PageBreak to start Page 2 cleanly
    story.append(PageBreak())

    # ==================== PAGE 2 ====================
    # Section 4: Network Configuration on Intel X710/X520
    story.append(Paragraph("4. Network Interfaces: 10G Intel SFP+ Port as vmbr0 Uplink (/etc/network/interfaces)", h1_style))
    story.append(Paragraph("Plug 10G DAC cables into <b>Port 0 of the Intel X710/X520 PCIe NIC</b>. Identify the port with <code>ip -br link</code> (typically <code>ens1f0</code> or <code>eno12399np0</code>):", body_style))

    intf_code = """# Configuration on dlnode7 (MAC f8:f2:1e:c2:9f:b0):
cat << 'EOF' > /etc/network/interfaces
auto lo
iface lo inet loopback

# Intel X710 10G SFP+ Port 0
iface ens1f0 inet manual

# Unified 10G SFP+ Management Bridge (/23 subnet: 255.255.254.0)
auto vmbr0
iface vmbr0 inet static
    address 10.40.172.13/23
    gateway 10.40.172.1
    bridge-ports ens1f0
    bridge-stp off
    bridge-fd 0
EOF
ifreload -a

# On dlnode8: Use address 10.40.172.14/23 | On dlnode9: Use address 10.40.172.15/23"""

    t_intf = Table([[Paragraph(intf_code.replace('\n', '<br/>'), code_style)]], colWidths=[522])
    t_intf.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), CODE_BG),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_intf)
    story.append(Spacer(1, 3))

    # Section 5: ZFS Memory Hardening & RAIDZ2 Pool Creation
    story.append(Paragraph("5. Host Memory Protection & 10-Disk ZFS RAIDZ2 Pool Setup", h1_style))
    
    callout_content = [
        Paragraph("<b>EXACT PRODUCTION SPECIFICATION:</b> Matches running node <code>dlnode1</code> (10.40.172.5). ZFS ARC cache is hard-locked to <b>16 GB</b> (<code>17179869184</code> bytes). The pool name is <b><code>zfspool</code></b>. Drives are 10x Enterprise HDDs configured in <b>RAIDZ2</b> with <code>ashift=12</code>.", ParagraphStyle('WarnText', parent=callout_style, textColor=ACCENT_RED))
    ]
    t_callout = Table([callout_content], colWidths=[522])
    t_callout.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FFF5F5")),
        ('BOX', (0, 0), (-1, -1), 1, ACCENT_RED),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_callout)
    story.append(Spacer(1, 3))

    zfs_code = """# 1. Lock ZFS ARC to 16 GB max (matches production dlnode1):
echo "options zfs zfs_arc_max=17179869184" > /etc/modprobe.d/zfs.conf
update-initramfs -u

# 2. Verify all 10 SAS/SATA data drives are visible in JBOD mode:
ls -l /dev/disk/by-id/scsi-*

# 3. Create ZFS RAIDZ2 pool 'zfspool' across all 10 drives (dlnode7 Seagate, dlnode8 WD DC):
zpool create -f -o ashift=12 zfspool raidz2 \\
    /dev/disk/by-id/scsi-<DRIVE_1> \\
    /dev/disk/by-id/scsi-<DRIVE_2> \\
    /dev/disk/by-id/scsi-<DRIVE_3> \\
    /dev/disk/by-id/scsi-<DRIVE_4> \\
    /dev/disk/by-id/scsi-<DRIVE_5> \\
    /dev/disk/by-id/scsi-<DRIVE_6> \\
    /dev/disk/by-id/scsi-<DRIVE_7> \\
    /dev/disk/by-id/scsi-<DRIVE_8> \\
    /dev/disk/by-id/scsi-<DRIVE_9> \\
    /dev/disk/by-id/scsi-<DRIVE_10>

# 4. Tune pool properties for high performance & durability:
zfs set compression=lz4 zfspool
zfs set atime=off zfspool
zpool status zfspool    # Confirm: state ONLINE, raidz2 with 8 data + 2 parity drives"""

    t_zfs = Table([[Paragraph(zfs_code.replace('\n', '<br/>'), code_style)]], colWidths=[522])
    t_zfs.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), CODE_BG),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_zfs)

    # Force PageBreak to start Page 3 cleanly
    story.append(PageBreak())

    # ==================== PAGE 3 ====================
    # Section 6: Cluster Creation over 10G SFP+
    story.append(Paragraph("6. Cluster Creation & Node Joining Commands (Over 10G SFP+)", h1_style))
    story.append(Paragraph("Corosync communicates at 10 Gbps wire-speed across <code>10.40.172.x/23</code> with sub-millisecond latency. Run these sequential terminal commands:", body_style))

    cluster_code = """# -------------------------------------------------------------
# STEP 1: Execute on dlnode7 (Cluster Master):
# -------------------------------------------------------------
pvecm create scaleinn-fbd --link0 10.40.172.13

# -------------------------------------------------------------
# STEP 2: Execute on dlnode8 (Join Master):
# -------------------------------------------------------------
pvecm add 10.40.172.13 --link0 10.40.172.14

# -------------------------------------------------------------
# STEP 3: Execute on dlnode9 (Join Master):
# -------------------------------------------------------------
pvecm add 10.40.172.13 --link0 10.40.172.15

# -------------------------------------------------------------
# STEP 4: Register ZFS Storage Pool in Proxmox Datacenter via CLI:
# -------------------------------------------------------------
pvesm add zfspool zfspool --pool zfspool --content rootdir,images --sparse 0 --nodes dlnode7,dlnode8,dlnode9

# -------------------------------------------------------------
# STEP 5: Force 10G SFP+ Migration & Snapshot Fabric via CLI:
# -------------------------------------------------------------
echo "migration: network=10.40.172.0/23,type=secure" >> /etc/pve/datacenter.cfg"""

    t_cluster = Table([[Paragraph(cluster_code.replace('\n', '<br/>'), code_style)]], colWidths=[522])
    t_cluster.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), CODE_BG),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_cluster)
    story.append(Spacer(1, 3))

    # Section 7: On-Site Acceptance Checklist
    story.append(Paragraph("7. On-Site Acceptance & Hardware Verification Checklist", h1_style))
    test_data = [
        [Paragraph("<b>Validation Test</b>", table_header), Paragraph("<b>Execution Procedure</b>", table_header), Paragraph("<b>Expected Criteria</b>", table_header), Paragraph("<b>Sign-off</b>", table_header)],
        [Paragraph("JBOD / HBA Disks", table_cell), Paragraph("<code>lsblk</code> or <code>lsscsi</code> on all nodes", table_cell), Paragraph("All 10 SAS/SATA HDDs and 2 SSDs visible", table_cell), Paragraph("[ &nbsp; ] Pass", table_cell)],
        [Paragraph("ZFS RAIDZ2 Status", table_cell), Paragraph("<code>zpool status zfspool</code> on all nodes", table_cell), Paragraph("State: ONLINE, 10 drives (8 data + 2 parity)", table_cell), Paragraph("[ &nbsp; ] Pass", table_cell)],
        [Paragraph("10G Line Speed Test", table_cell), Paragraph("<code>iperf3 -c 10.40.172.14</code> from dlnode7", table_cell), Paragraph("9+ Gbps line-speed throughput on Intel X710", table_cell), Paragraph("[ &nbsp; ] Pass", table_cell)],
        [Paragraph("Corosync Health", table_cell), Paragraph("<code>corosync-cfgtool -s</code> on all nodes", table_cell), Paragraph("LINK 0 active, 0 packet loss, sub-ms latency", table_cell), Paragraph("[ &nbsp; ] Pass", table_cell)],
        [Paragraph("Live Migration", table_cell), Paragraph("Migrate active test VM between dlnode7 and dlnode8", table_cell), Paragraph("Sub-second cutover, 10G network utilized", table_cell), Paragraph("[ &nbsp; ] Pass", table_cell)],
        [Paragraph("Node Quorum Test", table_cell), Paragraph("Reboot dlnode9 while observing cluster state", table_cell), Paragraph("Remaining 2 nodes hold quorum (2/3 votes)", table_cell), Paragraph("[ &nbsp; ] Pass", table_cell)]
    ]
    t_test = Table(test_data, colWidths=[95, 175, 175, 77])
    t_test.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
    ]))
    story.append(t_test)
    story.append(Spacer(1, 6))

    # Section 8: Sign-off Block
    sign_data = [
        [Paragraph("<b>Lead Deployment Engineer:</b>", table_cell), Paragraph("<b>Faridabad Site Coordinator:</b>", table_cell)],
        [Paragraph("Signature: __________________________<br/>Name: <b>Nishu Saini</b><br/>Date: 19 / 11 / 2026", table_cell),
         Paragraph("Signature: __________________________<br/>Name: <b>Vipin Venu</b><br/>Date: 19 / 11 / 2026", table_cell)]
    ]
    t_sign = Table(sign_data, colWidths=[261, 261])
    t_sign.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('BACKGROUND', (0, 0), (-1, -1), BG_LIGHT),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_sign)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Proxmox PDF successfully generated: {filename}")

if __name__ == '__main__':
    output_path = "/home/nishusaini/Desktop/Innspark/Palo Alto Firewall /Faridabad_Proxmox_Cluster_ZFS_Guide.pdf"
    build_pdf(output_path)
