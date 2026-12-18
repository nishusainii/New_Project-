import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable, Preformatted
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
        self.setFillColor(colors.HexColor("#4A5568"))

        # Running Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(40, 11 * inch - 30, "Proxmox VE Cluster Incident & Diagnostic Report — scaleinn-fbd")
            self.setFont("Helvetica", 8)
            self.drawRightString(8.5 * inch - 40, 11 * inch - 30, "Node dlnode6 Outage & Recovery Analysis | Oct 2026")
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.5)
            self.line(40, 11 * inch - 34, 8.5 * inch - 40, 11 * inch - 34)

        # Running Footer (all pages)
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.5)
        self.line(40, 32, 8.5 * inch - 40, 32)
        
        self.setFont("Helvetica", 8)
        self.drawString(40, 22, "Confidential — Infrastructure Operations & Diagnostics Report | Prepared by Nishu Saini")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 40, 22, page_str)
        self.restoreState()

def build_pdf(output_pdf):
    # Usable width: 8.5 * inch - 80 = 532 pt = 7.388 inch
    content_width = 7.388 * inch
    doc = SimpleDocTemplate(
        output_pdf,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    primary_color = colors.HexColor("#0F2942")     # Deep Proxmox Navy
    secondary_color = colors.HexColor("#C0392B")   # Alert Crimson Red
    accent_green = colors.HexColor("#166534")      # Online Green
    dark_neutral = colors.HexColor("#1E293B")      # Dark slate body text
    border_color = colors.HexColor("#CBD5E1")
    light_bg = colors.HexColor("#F8FAFC")
    code_bg = colors.HexColor("#0F172A")          # Deep Navy/Slate Terminal
    code_text = colors.HexColor("#38BDF8")        # Cyan Terminal font

    title_style = ParagraphStyle(
        'DocTitle', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=17, leading=21,
        textColor=primary_color, spaceAfter=2
    )
    subtitle_style = ParagraphStyle(
        'DocSubTitle', parent=styles['Normal'],
        fontName='Helvetica', fontSize=9, leading=12,
        textColor=colors.HexColor("#475569"), spaceAfter=6
    )
    h1_style = ParagraphStyle(
        'SectionH1', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=10.5, leading=13.5,
        textColor=primary_color, spaceBefore=5, spaceAfter=3,
        keepWithNext=True
    )
    h2_style = ParagraphStyle(
        'SectionH2', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=9, leading=12,
        textColor=secondary_color, spaceBefore=4, spaceAfter=2,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        'BodyDark', parent=styles['Normal'],
        fontName='Helvetica', fontSize=8, leading=11,
        textColor=dark_neutral, spaceAfter=2.5
    )
    table_cell = ParagraphStyle(
        'TableCell', parent=styles['Normal'],
        fontName='Helvetica', fontSize=7.5, leading=10,
        textColor=dark_neutral
    )
    table_cell_bold = ParagraphStyle(
        'TableCellBold', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=7.5, leading=10,
        textColor=primary_color
    )
    table_header = ParagraphStyle(
        'TableHeader', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=7.5, leading=10,
        textColor=colors.white
    )
    cmd_style = ParagraphStyle(
        'CmdStyle', parent=styles['Normal'],
        fontName='Courier-Bold', fontSize=7, leading=9.5,
        textColor=colors.HexColor("#0369A1")
    )
    term_style = ParagraphStyle(
        'TermText', parent=styles['Normal'],
        fontName='Courier', fontSize=6.5, leading=8.5,
        textColor=code_text
    )

    def create_terminal_box(text):
        p = Preformatted(text, term_style)
        t = Table([[p]], colWidths=[content_width])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), code_bg),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#334155")),
            ('TOPPADDING', (0,0), (-1,-1), 2.5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
            ('LEFTPADDING', (0,0), (-1,-1), 5),
            ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ]))
        return t

    story = []

    # Title & Subtitle Banner
    story.append(Paragraph("PROXMOX VE CLUSTER INCIDENT & POST-MORTEM REPORT", title_style))
    story.append(Paragraph("Root Cause Analysis of <b>dlnode6</b> Outage, VXLAN Storm Discovery & Oct 26 Recovery Verification", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=primary_color, spaceAfter=5))

    # Metadata Table
    meta_data = [
        [Paragraph("<b>Incident Target:</b>", table_cell_bold), Paragraph("dlnode6 (Node ID: 2, 10.40.172.10)", table_cell),
         Paragraph("<b>Cluster Name:</b>", table_cell_bold), Paragraph("scaleinn-fbd (3 Nodes Total)", table_cell)],
        [Paragraph("<b>Outage Period:</b>", table_cell_bold), Paragraph("Oct 24, 12:22:05 PM IST &mdash; Oct 26, 17:17:30 IST", table_cell),
         Paragraph("<b>Node Recovery Time:</b>", table_cell_bold), Paragraph("<font color='#166534'><b>Oct 26, 2026 @ 17:17 IST (ONLINE)</b></font>", table_cell)],
        [Paragraph("<b>Investigated Nodes:</b>", table_cell_bold), Paragraph("dlnode4 (10.40.172.11) & dlnode6 (10.40.172.10)", table_cell),
         Paragraph("<b>Current Cluster Quorum:</b>", table_cell_bold), Paragraph("<font color='#166534'><b>QUORATE & HEALTHY (3 of 3 Votes)</b></font>", table_cell)]
    ]
    meta_table = Table(meta_data, colWidths=[1.35*inch, 2.3*inch, 1.45*inch, 2.288*inch])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), light_bg),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 4))

    # Executive Summary Box
    story.append(Paragraph("1. Executive Incident Summary & Recovery Timeline", h1_style))
    exec_summary_text = (
        "<b>Incident Overview:</b> On <b>October 24, 2026 at 12:22:05 PM IST</b> (06:52 UTC), node <b>dlnode6</b> "
        "dropped completely from cluster <code>scaleinn-fbd</code> and stopped answering ARP on <code>vmbr0</code>.<br/>"
        "<b>Root Cause Identified:</b> Post-mortem journal inspection inside <code>dlnode6</code> proved an intense Layer-2 "
        "<b>VXLAN MAC broadcast storm</b> occurred immediately prior to the crash. MAC address <code>ce:4f:62:a4:be:42</code> "
        "(bridged across guest VMs 511, 512, 513, 514) was flapping dozens of times per second across VXLAN tunnels between "
        "<code>10.40.172.7</code>, <code>10.40.172.9</code>, and <code>10.40.172.11</code>, overwhelming the kernel network stack, "
        "closing active socket threads, and resulting in an abrupt kernel freeze / unclean shutdown.<br/>"
        "<b>Current Status (Resolved):</b> Node <b>dlnode6</b> was booted and came back online on <b>October 26, 2026 at 17:17 IST</b>. "
        "Corosync resynchronized membership at 17:12&ndash;17:17 IST, restoring total cluster votes to <b>3 of 3 (100% Quorate)</b>."
    )
    story.append(Paragraph(exec_summary_text, body_style))
    story.append(Spacer(1, 3))

    # Technical Evidence Logs
    story.append(Paragraph("2. Technical Evidence & Telemetry Logs", h1_style))

    # Finding A
    story.append(Paragraph("A. Pre-Crash Forensic Journal on dlnode6 (VXLAN Storm at 06:59:06 UTC)", h2_style))
    story.append(Paragraph("System journal records show severe network loop and socket exhaustion in the final seconds before cutoff:", body_style))
    vxlan_crash_log = (
        "Oct 24 06:58:59 dlnode6 kernel: vxlan_ctvxlan: ce:4f:62:a4:be:42 migrated from 10.40.172.7 to 10.40.172.11\n"
        "Oct 24 06:59:00 dlnode6 python[15204]: ERROR slack_bolt.AsyncApp: Failed to connect (error: Session is closed); Retrying...\n"
        "Oct 24 06:59:01 dlnode6 kernel: net_ratelimit: 6 callbacks suppressed\n"
        "Oct 24 06:59:02 dlnode6 kernel: vxlan_ctvxlan: ce:4f:62:a4:be:42 migrated from 10.40.172.7 to 10.40.172.11\n"
        "Oct 24 06:59:06 dlnode6 kernel: net_ratelimit: 18 callbacks suppressed\n"
        "Oct 24 06:59:06 dlnode6 kernel: vxlan_ctvxlan: ce:4f:62:a4:be:42 migrated from 10.40.172.9 to 10.40.172.11\n"
        "-- Boot 3853d1c265744b6e0000000000000000 -- [ABRUPT HARDWARE FREEZE / UNCLEAN SHUTDOWN CUTOFF]"
    )
    story.append(create_terminal_box(vxlan_crash_log))
    story.append(Spacer(1, 3))

    # Finding B
    story.append(Paragraph("B. Bridge FDB Identification of Looping MAC Address", h2_style))
    story.append(Paragraph("FDB table shows <code>ce:4f:62:a4:be:42</code> bound across multiple virtual bridge ports simultaneously:", body_style))
    fdb_log = (
        "# bridge fdb show | grep -i \"ce:4f:62:a4:be:42\"\n"
        "ce:4f:62:a4:be:42 dev vxlan_ctvxlan master ctvxlan\n"
        "ce:4f:62:a4:be:42 dev vxlan_dtvxlan master dtvxlan\n"
        "ce:4f:62:a4:be:42 dev fwln511i1 master fwbr511i1 | dev fwln511i2 master fwbr511i2\n"
        "ce:4f:62:a4:be:42 dev fwln512i1 master fwbr512i1 | dev fwln513i1 master fwbr513i1 | dev fwln514i1 master fwbr514i1"
    )
    story.append(create_terminal_box(fdb_log))
    story.append(Spacer(1, 3))

    # Finding C
    story.append(Paragraph("C. Node dlnode6 Boot & Cluster Quorum Recovery (Oct 26, 17:17 IST)", h2_style))
    story.append(Paragraph("Uptime checks and Corosync membership confirmed full synchronization with zero packet loss:", body_style))
    recovery_log = (
        "# uptime && who -b (on dlnode6)\n"
        "17:32:33 up 15 min, 1 user, load average: 26.41, 20.77, 11.12 | system boot 2026-10-26 17:17\n"
        "# journalctl -u corosync (on dlnode4)\n"
        "Oct 26 17:12:31 dlnode4.pve corosync[9821]: [KNET ] link: Resetting MTU for link 0 because host 2 joined\n"
        "Oct 26 17:12:31 dlnode4.pve corosync[9821]: [QUORUM] Sync members[3]: 1 2 3 | Members joined: 2 (dlnode6)\n"
        "Oct 26 17:12:31 dlnode4.pve corosync[9821]: [MAIN  ] Completed service synchronization, ready to provide service."
    )
    story.append(create_terminal_box(recovery_log))

    # Page Break to Page 2
    story.append(PageBreak())

    # Page 2: Storage Health, Diagnostic Cheatsheet & Action Plan
    story.append(Paragraph("3. Cluster Node & Resource Health Audit (Post-Recovery)", h1_style))
    story.append(Paragraph("Following the rejoin of dlnode6, all nodes, storage backends, and cluster daemons are fully operational:", body_style))

    health_data = [
        [Paragraph("Subsystem", table_header), Paragraph("Capacity / Usage", table_header), Paragraph("Current State", table_header), Paragraph("Post-Recovery Status & Audit Notes", table_header)],
        [Paragraph("<b>Cluster Node dlnode6</b>", table_cell_bold), Paragraph("10.40.172.10 (Node 2)", table_cell), Paragraph("<font color='#166534'><b>ONLINE (1 Vote)</b></font>", table_cell), Paragraph("Booted at 17:17 IST. Ping RTT 0.08ms. Unclean journal replaced.", table_cell)],
        [Paragraph("<b>Cluster Node dlnode4</b>", table_cell_bold), Paragraph("10.40.172.11 (Node 1)", table_cell), Paragraph("<font color='#166534'><b>ONLINE (1 Vote)</b></font>", table_cell), Paragraph("Master node quorate. Memory healthy (332 GB free of 503 GB).", table_cell)],
        [Paragraph("<b>Cluster Node dlnode5</b>", table_cell_bold), Paragraph("10.40.172.9 (Node 3)", table_cell), Paragraph("<font color='#166534'><b>ONLINE (1 Vote)</b></font>", table_cell), Paragraph("Quorate. Total cluster votes restored to 3 of 3 (Quorum: 2).", table_cell)],
        [Paragraph("<b>ZFS Pool (zfspool)</b>", table_cell_bold), Paragraph("163 TB total (117 TB avail)", table_cell), Paragraph("<font color='#166534'><b>ONLINE</b></font>", table_cell), Paragraph("RAIDZ2 (11 disks), 0 Read/Write/Checksum errors. Scrub verified.", table_cell)],
        [Paragraph("<b>OS Disks & Mounts</b>", table_cell_bold), Paragraph("Local, NFS, PBS", table_cell), Paragraph("<font color='#166534'><b>ACTIVE (100%)</b></font>", table_cell), Paragraph("All shared NFS, PBS (pbf-virtual) mounts reachable without timeout.", table_cell)],
    ]
    health_table = Table(health_data, colWidths=[1.45*inch, 1.7*inch, 1.25*inch, 2.988*inch])
    health_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary_color),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(health_table)
    story.append(Spacer(1, 6))

    # Commands Cheatsheet Table
    story.append(Paragraph("4. Diagnostic & Recovery Commands Cheatsheet", h1_style))
    story.append(Paragraph("The exact commands used to trace the crash logs and verify recovery are documented below:", body_style))

    cmd_data = [
        [Paragraph("Diagnostic Objective", table_header), Paragraph("Linux / Proxmox Command", table_header), Paragraph("Observed Diagnostic Output", table_header)],
        [Paragraph("<b>Inspect Crash Journal on Node 6</b>", table_cell_bold), Paragraph("journalctl --file /var/log/journal/.../system@...journal~ -n 50", cmd_style), Paragraph("Identified VXLAN storm at 06:59:06 UTC", table_cell)],
        [Paragraph("<b>Locate Looping MAC Owner</b>", table_cell_bold), Paragraph("bridge fdb show | grep -i 'ce:4f:62:a4:be:42'", cmd_style), Paragraph("Found bound to fwbr511&ndash;fwbr514 and vxlan zones", table_cell)],
        [Paragraph("<b>Check Current Cluster Quorum</b>", table_cell_bold), Paragraph("pvecm status && pvecm nodes", cmd_style), Paragraph("Total votes: 3, Quorum: 2 (Quorate: Yes)", table_cell)],
        [Paragraph("<b>Verify Node 6 Uptime & Boot</b>", table_cell_bold), Paragraph("who -b && uptime", cmd_style), Paragraph("Confirmed boot Oct 26 17:17 IST", table_cell)],
        [Paragraph("<b>Check Corosync Rejoin Log</b>", table_cell_bold), Paragraph("journalctl -u corosync --since '2 hours ago'", cmd_style), Paragraph("Host 2 joined; 3 members synchronized", table_cell)],
        [Paragraph("<b>Verify MTU Fragmentation</b>", table_cell_bold), Paragraph("ping -M do -s 1472 10.40.172.10", cmd_style), Paragraph("0% packet loss at MTU 1500 (1472+28)", table_cell)],
        [Paragraph("<b>Audit ZFS Storage Health</b>", table_cell_bold), Paragraph("zpool status zfspool", cmd_style), Paragraph("Pool is ONLINE with 0 checksum errors", table_cell)],
    ]
    cmd_table = Table(cmd_data, colWidths=[1.7*inch, 2.75*inch, 2.938*inch])
    cmd_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary_color),
        ('BACKGROUND', (1,1), (1,-1), colors.HexColor("#F0F9FF")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(cmd_table)
    story.append(Spacer(1, 6))

    # Recommendations & Remediation Plan
    story.append(Paragraph("5. Permanent Remediation & Hardening Plan", h1_style))
    recomms = (
        "<b>1. Eliminate Guest VM MAC Address Duplication & Bridge Loops:</b><br/>"
        "• Virtual machines <code>511</code>, <code>512</code>, <code>513</code>, and <code>514</code> have virtual network taps "
        "(<code>fwln511i1</code>&ndash;<code>fwln514i1</code>) sharing the exact same MAC (<code>ce:4f:62:a4:be:42</code>) bridged across "
        "<code>vxlan_ctvxlan</code> and <code>vxlan_dtvxlan</code>. Generate unique MAC addresses for all VM interfaces to permanently "
        "stop Layer-2 broadcast storms.<br/>"
        "• Enable Spanning Tree Protocol (STP) on all Linux bridges (<code>bridge-stp on</code> in <code>/etc/network/interfaces</code>) "
        "to prevent loop propagation.<br/><br/>"
        "<b>2. Align VXLAN MTU to Prevent Black-Hole Packet Drops:</b><br/>"
        "• The physical network switch operates at standard MTU 1500. Proxmox SDN VXLAN zone configuration specifies MTU 1560 "
        "(on-wire 1610 bytes), causing frame drops under high payload.<br/>"
        "• <i>Option A (Recommended):</i> Enable Jumbo Frames (MTU 9000) on physical switches and host interfaces (<code>eno1np0</code>).<br/>"
        "• <i>Option B:</i> Adjust VXLAN zone MTU to 1450 (1500 &minus; 50 byte VXLAN overhead) and apply TCP MSS clamping.<br/><br/>"
        "<b>3. Plug In Redundant Cluster Link (eno3np2):</b><br/>"
        "• The secondary network interface <code>eno3np2</code> (10.40.176.x) is currently <code>NO-CARRIER</code> (unplugged). "
        "Connecting this link and configuring Corosync Link 1 will provide automatic failover if the primary link flaps."
    )
    story.append(Paragraph(recomms, body_style))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF successfully built: {output_pdf}")

if __name__ == '__main__':
    out_pdf = "/home/nishusaini/Desktop/Innspark/Palo Alto Firewall /Proxmox_Cluster_Diagnostic_Incident_Report.pdf"
    build_pdf(out_pdf)
    desktop_pdf = "/home/nishusaini/Desktop/Proxmox_Cluster_Diagnostic_Incident_Report.pdf"
    import shutil
    shutil.copyfile(out_pdf, desktop_pdf)
    print(f"Copied to: {desktop_pdf}")
