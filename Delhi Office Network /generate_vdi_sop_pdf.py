#!/usr/bin/env python3
"""
Enterprise Standard Operating Procedure (SOP) PDF Generator
Title: Windows VDI Offline Rust Upgrade & SSH Tunneling Implementation Guide
Author: Nishu Saini (Tech ID: CISAI/827)
"""

import os
import sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

PDF_PATH = "/home/nishusaini/Desktop/Innspark/Delhi Office Network /Windows_VDI_Offline_Rust_Upgrade_SOP.pdf"

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#718096"))

        # Header (Pages 2+)
        if self._pageNumber > 1:
            self.drawString(54, 750, "SOP: Windows VDI Offline Rust Upgrade & SSH Bastion Tunneling")
            self.drawRightString(612 - 54, 750, "Innspark / CISAI IT Infrastructure")
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.5)
            self.line(54, 744, 612 - 54, 744)

        # Footer (All pages)
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.5)
        self.line(54, 45, 612 - 54, 45)
        
        self.drawString(54, 32, "Confidential - Internal IT Operations Only | Engineer: Nishu Saini (CISAI/827)")
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(612 - 54, 32, page_text)
        self.restoreState()


def build_pdf():
    doc = SimpleDocTemplate(
        PDF_PATH,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#1A365D'),
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor('#2B6CB0'),
        spaceAfter=14
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=17,
        textColor=colors.HexColor('#1A365D'),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor('#2D3748'),
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#2D3748'),
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=body_style,
        leftIndent=14,
        firstLineIndent=-10,
        spaceAfter=4
    )

    code_style = ParagraphStyle(
        'Code_Custom',
        parent=styles['Code'],
        fontName='Courier',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#1A202C'),
        backColor=colors.HexColor('#EDF2F7'),
        borderPadding=(5, 7, 5, 7),
        spaceBefore=4,
        spaceAfter=6,
        keepWithNext=True
    )

    callout_style = ParagraphStyle(
        'Callout_Custom',
        parent=body_style,
        fontName='Helvetica-Oblique',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#2C5282'),
        backColor=colors.HexColor('#EBF8FF'),
        borderPadding=(6, 8, 6, 8),
        spaceBefore=4,
        spaceAfter=8
    )

    story = []

    # Title & Metadata
    story.append(Paragraph("STANDARD OPERATING PROCEDURE (SOP)", title_style))
    story.append(Paragraph("Windows VDI Offline Rust Upgrade & Bastion SSH Port Forwarding Guide", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#1A365D'), spaceAfter=10))

    meta_data = [
        [
            Paragraph("<b>Document ID:</b> SOP-INFRA-2026-089", body_style),
            Paragraph("<b>Target System:</b> Windows 10 VDI (192.168.28.202)", body_style)
        ],
        [
            Paragraph("<b>Author / Lead:</b> Nishu Saini (CISAI/827)", body_style),
            Paragraph("<b>Target User:</b> janit_k", body_style)
        ],
        [
            Paragraph("<b>Department:</b> IT Infrastructure & Network Ops", body_style),
            Paragraph("<b>Intermediate Bastion:</b> it-proxy (192.168.29.176)", body_style)
        ],
        [
            Paragraph("<b>Date / Status:</b> 17-Nov-2026 | Completed", body_style),
            Paragraph("<b>Package Installed:</b> Rust 1.100.0 (x86_64 MSVC) + VS Build Tools", body_style)
        ]
    ]

    meta_table = Table(meta_data, colWidths=[250, 254])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F7FAFC')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E0')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # Section 1: Executive Summary & Objective
    story.append(Paragraph("1. Executive Summary & Objective", h1_style))
    story.append(Paragraph(
        "A critical developer build dependency required upgrading the Rust toolchain (rustc and cargo) from legacy version 1.90.0 "
        "to version 1.95.0 or later, alongside the Visual Studio 2022 C++ Build Tools (MSVC v143 workload) on an isolated engineering VDI "
        "(IP: 192.168.28.202, User: janit_k). Because the VDI is deployed in an air-gapped subnet without direct Internet connectivity "
        "and inbound management access is restricted by corporate firewall policies, standard online updates (rustup update) could not be executed directly.",
        body_style
    ))
    story.append(Paragraph(
        "This SOP details the end-to-end technical procedure engineered to: (1) establish an encrypted SSH local port forwarding tunnel via an intermediate Linux bastion "
        "(it-proxy: 192.168.29.176), (2) access the remote desktop via Remmina RDP, (3) overcome network perimeter firewall blocks by leveraging RDP client drive redirection "
        "(\\tsclient), (4) stage 300MB+ standalone offline MSI and executable packages, and (5) perform the offline installation and toolchain validation.",
        body_style
    ))
    story.append(Spacer(1, 6))

    # Section 2: Architecture & Traffic Flow
    story.append(Paragraph("2. Network Architecture & Tunneling Topology", h1_style))
    story.append(Paragraph(
        "Direct RDP access (TCP port 3389) from local administrator workstations across VLAN boundaries is blocked by default at the firewall. "
        "However, administrative SSH access (TCP port 22) is permitted to the Linux jump server (it-proxy). By establishing an SSH Local Port Forward, "
        "the local client workstation encapsulates RDP protocol packets inside the authenticated SSH tunnel, terminating at the bastion, which forwards "
        "traffic to the target VDI at Layer 3/4.",
        body_style
    ))

    arch_data = [
        [
            Paragraph("<b>Layer / Stage</b>", body_style),
            Paragraph("<b>IP Address & Host</b>", body_style),
            Paragraph("<b>Port & Protocol</b>", body_style),
            Paragraph("<b>Role in Procedure</b>", body_style)
        ],
        [
            Paragraph("Client Workstation", body_style),
            Paragraph("192.168.28.43 (Admin Laptop)", body_style),
            Paragraph("127.0.0.1:3389 (Local)", body_style),
            Paragraph("Initiates SSH tunnel & runs Remmina GUI with shared folder", body_style)
        ],
        [
            Paragraph("Bastion Host", body_style),
            Paragraph("192.168.29.176 (it-proxy)", body_style),
            Paragraph("Port 22 (SSH)", body_style),
            Paragraph("Authenticates user 'yash' and proxies RDP stream to VDI", body_style)
        ],
        [
            Paragraph("Target Endpoint", body_style),
            Paragraph("192.168.28.202 (Windows VDI)", body_style),
            Paragraph("Port 3389 (RDP)", body_style),
            Paragraph("Receives decrypted RDP session; user 'janit_k'", body_style)
        ]
    ]

    arch_table = Table(arch_data, colWidths=[95, 145, 105, 159])
    arch_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2B6CB0')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E0')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(arch_table)
    story.append(Spacer(1, 10))

    # Section 3: Step-by-Step Execution Guide
    story.append(Paragraph("3. Step-by-Step Implementation Procedure", h1_style))

    # Step 1
    story.append(Paragraph("Step 1: Establishing the Secure SSH RDP Tunnel", h2_style))
    story.append(Paragraph(
        "On the administrator's local Linux workstation, establish a local port-forwarding tunnel mapping local port 3389 to the target Windows VDI via the bastion host:",
        body_style
    ))
    story.append(Paragraph(
        "# Execute on local administrator terminal:<br/>"
        "ssh -L 3389:192.168.28.202:3389 yash@192.168.29.176",
        code_style
    ))
    story.append(Paragraph(
        "<b>Important Operational Rule:</b> This command must be executed on the <i>local client machine</i>, not inside the remote bastion shell. "
        "Running it inside the bastion creates a loopback forward on the server rather than exposing the port to the local desktop.",
        callout_style
    ))

    # Step 2
    story.append(Paragraph("Step 2: Staging Offline Packages on the Local Machine", h2_style))
    story.append(Paragraph(
        "Because the Windows VDI lacks internet connectivity and the bastion host's UFW firewall actively drops non-standard HTTP traffic (port 8080) "
        "and inbound SSH from the VDI subnet, the installer packages stored on the proxy (/home/yash/offline-tools/) were pulled to the administrator's "
        "local Downloads folder via SCP over the authorized management connection:",
        body_style
    ))
    story.append(Paragraph(
        "# Pull offline Rust MSI installer (309 MB):<br/>"
        "scp yash@192.168.29.176:/home/yash/offline-tools/rust-1.100.0-x86_64-pc-windows-msvc.msi ~/Downloads/<br/><br/>"
        "# Pull Visual Studio Build Tools bootstrapper (4.4 MB):<br/>"
        "scp yash@192.168.29.176:/home/yash/offline-tools/vs_BuildTools.exe ~/Downloads/",
        code_style
    ))

    # Step 3
    story.append(Paragraph("Step 3: Configuring Remmina RDP Shared Drive Redirection", h2_style))
    story.append(Paragraph(
        "To bypass all inter-subnet firewall and network socket limitations, the procedure utilized native RDP Device Redirection (rdpdr / tsclient). "
        "The administrator's local ~/Downloads folder is mapped directly into the Windows VDI kernel as a virtual network share:",
        body_style
    ))
    story.append(Paragraph("- Disconnect any active Remmina session to 127.0.0.1:3389.", bullet_style))
    story.append(Paragraph("- In Remmina, edit the connection profile: <b>Basic</b> tab &gt; <b>Share folder</b>.", bullet_style))
    story.append(Paragraph("- Select path: <code>/home/nishusaini/Downloads</code> and check <b>Share clipboard</b>.", bullet_style))
    story.append(Paragraph("- Click <b>Save and Connect</b>. Authenticate with username <code>janit_k</code>.", bullet_style))

    # Step 4
    story.append(Paragraph("Step 4: Ingesting Packages Inside Windows VDI", h2_style))
    story.append(Paragraph(
        "Inside the active RDP session, the shared local directory mounts as a virtual UNC path under <code>\\\\tsclient\\</code>:",
        body_style
    ))
    story.append(Paragraph("- Open File Explorer (Win + E) and navigate to <b>This PC</b>.", bullet_style))
    story.append(Paragraph("- Access redirected drive: <code>\\\\tsclient\\_home_nishusaini_Downloads</code>.", bullet_style))
    story.append(Paragraph("- Copy <code>rust-1.100.0-x86_64-pc-windows-msvc.msi</code> and <code>vs_BuildTools.exe</code> to <code>C:\\Users\\janit_k\\Desktop\\</code>.", bullet_style))

    # Step 5
    story.append(Paragraph("Step 5: Executing Offline Toolchain Installation & Configuration", h2_style))
    story.append(Paragraph("- <b>Rust Toolchain:</b> Execute <code>rust-1.100.0-x86_64-pc-windows-msvc.msi</code>. Accept standard license, retain default target path (<code>C:\\Program Files\\Rust</code>), and complete installation.", bullet_style))
    story.append(Paragraph("- <b>Visual Studio Build Tools:</b> Launch <code>vs_BuildTools.exe</code>. In the workload selector, enable <b>Desktop development with C++</b> (ensuring MSVC v143 toolset and Windows 10/11 SDK are selected) and commit the installation.", bullet_style))

    # Step 6
    story.append(Paragraph("Step 6: Post-Deployment Verification & Toolchain Audit", h2_style))
    story.append(Paragraph(
        "Close all active shell sessions to reload system PATH variables. Open a fresh Command Prompt (CMD) as user <code>janit_k</code> and execute verification queries:",
        body_style
    ))
    story.append(Paragraph(
        "C:\\Users\\janit_k&gt; rustc --version<br/>"
        "rustc 1.100.0 (x86_64-pc-windows-msvc)<br/><br/>"
        "C:\\Users\\janit_k&gt; cargo --version<br/>"
        "cargo 1.100.0<br/><br/>"
        "C:\\Users\\janit_k&gt; where rustc<br/>"
        "C:\\Program Files\\Rust\\bin\\rustc.exe",
        code_style
    ))
    story.append(Spacer(1, 6))

    # Section 4: Troubleshooting Matrix
    story.append(Paragraph("4. Technical Troubleshooting & Root Cause Analysis", h1_style))

    trouble_data = [
        [
            Paragraph("<b>Observed Error / Symptom</b>", body_style),
            Paragraph("<b>Underlying Root Cause</b>", body_style),
            Paragraph("<b>Resolution Applied</b>", body_style)
        ],
        [
            Paragraph("<code>curl: (7) Failed to connect to 192.168.29.176 port 8080</code>", body_style),
            Paragraph("Bastion host UFW firewall is active (ENABLED=yes) and drops incoming TCP 8080 requests.", body_style),
            Paragraph("Avoided exposing HTTP port. Staged files locally and leveraged RDP virtual channel redirection.", body_style)
        ],
        [
            Paragraph("<code>ssh: connect to host port 22: Connection refused</code>", body_style),
            Paragraph("Proxy SSH daemon / UFW policy restricts incoming SSH connections from VDI subnet (192.168.28.202).", body_style),
            Paragraph("Pulled packages to admin client workstation over authorized management subnet instead.", body_style)
        ],
        [
            Paragraph("<code>\\\\tsclient: This folder is empty</code>", body_style),
            Paragraph("RDP session was initiated via Quick Connect before folder sharing was defined in the profile.", body_style),
            Paragraph("Configured sharefolder in Remmina profile and executed a reconnect to trigger RDP device driver handshake.", body_style)
        ],
        [
            Paragraph("<code>rustup update: Network connection failed</code>", body_style),
            Paragraph("VDI is air-gapped without default internet gateway routing.", body_style),
            Paragraph("Deployed standalone offline MSI installer containing pre-compiled 64-bit MSVC binaries.", body_style)
        ]
    ]

    trouble_table = Table(trouble_data, colWidths=[150, 160, 194])
    trouble_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2D3748')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E0')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(trouble_table)
    story.append(Spacer(1, 10))

    # Sign-off box
    story.append(Paragraph("5. Operational Sign-Off & Ticket Closure", h1_style))
    sign_data = [
        [
            Paragraph("<b>Work Completed By:</b> Nishu Saini", body_style),
            Paragraph("<b>Tech ID:</b> CISAI/827", body_style),
            Paragraph("<b>Target Request:</b> Upgrade Rust to &gt;= 1.95.0", body_style)
        ],
        [
            Paragraph("<b>Delivered Version:</b> Rust 1.100.0 (MSVC)", body_style),
            Paragraph("<b>Build Environment:</b> VS Build Tools 2022 v143", body_style),
            Paragraph("<b>Status:</b> Verified & Closed", body_style)
        ]
    ]
    sign_table = Table(sign_data, colWidths=[170, 160, 174])
    sign_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#EDF2F7')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E0')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(sign_table)

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[+] Successfully generated SOP PDF at: {PDF_PATH}")

if __name__ == "__main__":
    build_pdf()

