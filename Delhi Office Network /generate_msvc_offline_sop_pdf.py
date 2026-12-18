#!/usr/bin/env python3
"""
Enterprise Standard Operating Procedure (SOP) PDF Generator
Title: Air-Gapped Windows VDI MSVC C++ Build Tools & Rust Deployment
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

PDF_PATH = "/home/nishusaini/Desktop/Innspark/Delhi Office Network /Offline_MSVC_Build_Tools_Rust_Deployment_SOP.pdf"
DOWNLOAD_PATH = "/home/nishusaini/Downloads/Offline_MSVC_Build_Tools_Rust_Deployment_SOP.pdf"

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
            self.drawString(54, 750, "SOP: Air-Gapped Windows VDI MSVC C++ & Rust Toolchain Deployment")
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


def create_sop_pdf(output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom Palette
    c_primary = colors.HexColor("#1A365D")    # Deep Navy
    c_secondary = colors.HexColor("#2B6CB0")  # Corporate Blue
    c_dark = colors.HexColor("#2D3748")       # Charcoal
    c_bg = colors.HexColor("#F7FAFC")         # Off-white
    c_border = colors.HexColor("#E2E8F0")     # Light Grey
    c_accent = colors.HexColor("#C53030")     # Crimson Accent
    c_green = colors.HexColor("#22543D")      # Forest Green

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=c_primary,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#4A5568"),
        spaceAfter=12
    )

    sec_h1 = ParagraphStyle(
        'SecH1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=c_primary,
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )

    sec_h2 = ParagraphStyle(
        'SecH2',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13,
        textColor=c_secondary,
        spaceBefore=6,
        spaceAfter=3,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=c_dark,
        spaceAfter=5
    )

    body_bold = ParagraphStyle(
        'BodyBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#1A202C")
    )

    table_hdr = ParagraphStyle(
        'TableHdr',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.white
    )

    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=9.5,
        textColor=c_dark
    )

    table_cell_code = ParagraphStyle(
        'TableCellCode',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=9,
        textColor=c_dark
    )

    story = []

    # Title & Metadata Banner
    story.append(Paragraph("STANDARD OPERATING PROCEDURE", ParagraphStyle('TopBadge', fontName='Helvetica-Bold', fontSize=8, textColor=c_secondary, leading=10, spaceAfter=2)))
    story.append(Paragraph("Air-Gapped Windows VDI MSVC C++ Build Tools & Rust Deployment Guide", title_style))
    story.append(Paragraph("Comprehensive engineering procedure for resolving offline Visual Studio bootstrapper failures, digital signature verification errors, and deploying portable MSVC v143/v145 & Windows 11 SDK toolchains.", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=c_primary, spaceBefore=0, spaceAfter=8))

    # Meta Table
    meta_data = [
        [
            Paragraph("<b>Document ID:</b> SOP-INFRA-2026-092", table_cell),
            Paragraph("<b>Effective Date:</b> November 18, 2026", table_cell),
            Paragraph("<b>Classification:</b> Confidential / Internal IT", table_cell)
        ],
        [
            Paragraph("<b>Author / Engineer:</b> Nishu Saini (CISAI/827)", table_cell),
            Paragraph("<b>Department:</b> IT Infrastructure & Administration", table_cell),
            Paragraph("<b>Target System:</b> Windows 10 VDI (192.168.28.202)", table_cell)
        ],
        [
            Paragraph("<b>Requesting User:</b> Janit K (janit_k / janitk)", table_cell),
            Paragraph("<b>Toolchains:</b> Rust 1.100.0 (MSVC x64) + MSVC v143/v145", table_cell),
            Paragraph("<b>Status:</b> Fully Verified & Operational", table_cell)
        ]
    ]
    meta_table = Table(meta_data, colWidths=[175, 175, 154])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_bg),
        ('BOX', (0,0), (-1,-1), 0.5, c_border),
        ('INNERGRID', (0,0), (-1,-1), 0.5, c_border),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # Section 1: Executive Summary & Objective
    story.append(Paragraph("1. Executive Summary & Operational Context", sec_h1))
    story.append(Paragraph(
        "A developer VDI environment (Windows 10, IP: 192.168.28.202, User: janit_k) required an immediate toolchain upgrade from Rust 1.90.0 to Rust &gt;= 1.95.0 with the x86_64-pc-windows-msvc target and Microsoft Visual C++ Build Tools (MSVC v143/v145). The target VDI operates within a strictly isolated, air-gapped subnet without direct WAN connectivity or external gateway access. Standard web installers (vs_BuildTools.exe) and automated update managers fail completely due to the inability to reach Microsoft Content Delivery Networks.",
        body_style
    ))
    story.append(Paragraph(
        "This standard operating procedure outlines the end-to-end engineering methodology developed to overcome Microsoft installer certificate trust verification failures, bypass bootstrapper online dependencies, deploy the portable MSVC compiler toolchain and Windows 11 SDK libraries, and achieve 100% successful Rust project compilation.",
        body_style
    ))
    story.append(Spacer(1, 6))

    # Section 2: Technical Architecture & Topology
    story.append(Paragraph("2. Infrastructure Topology & Staging Data Flow", sec_h1))
    
    topo_data = [
        [Paragraph("Node / Entity", table_hdr), Paragraph("IP / Interface", table_hdr), Paragraph("Role in Procedure", table_hdr), Paragraph("Network State", table_hdr)],
        [
            Paragraph("Staging Windows PC", table_cell),
            Paragraph("192.168.254.2 (LAN)", table_cell_code),
            Paragraph("Downloads offline VS layout & installs full MSVC tools cleanly.", table_cell),
            Paragraph("Active Internet (WAN)", table_cell)
        ],
        [
            Paragraph("Admin Workstation", table_cell),
            Paragraph("192.168.254.10 (LAN)<br/>192.168.28.43 (Office)", table_cell_code),
            Paragraph("Linux laptop bridging LAN transfer and Remmina RDP session.", table_cell),
            Paragraph("Dual Interface / Bridge", table_cell)
        ],
        [
            Paragraph("Target Windows VDI", table_cell),
            Paragraph("192.168.28.202 (Subnet)", table_cell_code),
            Paragraph("Developer virtual desktop executing Rust 1.100 & MSVC link.exe.", table_cell),
            Paragraph("Air-Gapped (Zero WAN)", table_cell)
        ],
    ]
    topo_table = Table(topo_data, colWidths=[105, 115, 194, 90])
    topo_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_primary),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOX', (0,0), (-1,-1), 0.5, c_border),
        ('INNERGRID', (0,0), (-1,-1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_bg]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(topo_table)
    story.append(Spacer(1, 10))

    # Section 3: Diagnostic Root Cause Matrix
    story.append(Paragraph("3. Technical Obstacles & Root Cause Analysis Matrix", sec_h1))
    
    obs_data = [
        [Paragraph("Symptom / Error", table_hdr), Paragraph("Technical Root Cause", table_hdr), Paragraph("Implemented Resolution", table_hdr)],
        [
            Paragraph("<b>vs_BuildTools Stalled at 0 B/sec</b>", table_cell),
            Paragraph("Online bootstrapper (4.4 MB) requires real-time connection to Microsoft CDN servers.", table_cell),
            Paragraph("Switched to offline layout creation and standalone portable MSVC extraction.", table_cell)
        ],
        [
            Paragraph("<b>rustc Version Stuck at 1.90.0</b>", table_cell),
            Paragraph("Both 1.90 and 1.100 were installed; 1.90 folder had precedence in PATH environment.", table_cell),
            Paragraph("Reprioritized System PATH with Rust 1.100 at the top; granted Users RX permissions.", table_cell)
        ],
        [
            Paragraph("<b>OpcVerifier Error 0x80131509 InvalidCertificate</b>", table_cell),
            Paragraph("Air-gapped OS lacks updated Certificate Trust List (CTL) and offline CRL check times out.", table_cell),
            Paragraph("Extracted vs_installer.opc directly via tar; disabled WinTrust revocation check in registry.", table_cell)
        ],
        [
            Paragraph("<b>Setup Failed: No Internet Connection (NuGet)</b>", table_cell),
            Paragraph("Layout missing optional component Microsoft.VisualStudio.NuGet.BuildTools.vsix.", table_cell),
            Paragraph("Bypassed NuGet dependency by targeting Component.VC.Tools.x86.x64 directly.", table_cell)
        ],
        [
            Paragraph("<b>fatal error LNK1181: cannot open kernel32.lib</b>", table_cell),
            Paragraph("MSVC link.exe executed successfully but LIB environment variable lacked SDK paths.", table_cell),
            Paragraph("Configured LIB variable with Windows Kits 10 um/x64 and ucrt/x64 directories.", table_cell)
        ],
    ]
    obs_table = Table(obs_data, colWidths=[120, 194, 190])
    obs_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_secondary),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOX', (0,0), (-1,-1), 0.5, c_border),
        ('INNERGRID', (0,0), (-1,-1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_bg]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(obs_table)
    
    story.append(PageBreak())

    # Section 4: Implementation Steps
    story.append(Paragraph("4. Step-by-Step Implementation Procedure", sec_h1))
    
    story.append(Paragraph("Phase 1: Toolchain Preparation & Packaging on Staging Host (192.168.254.2)", sec_h2))
    story.append(Paragraph(
        "On the internet-enabled staging host, execute the official Visual Studio Build Tools setup selecting Desktop Development with C++ (MSVC v143/v145 and Windows 11 SDK). Once installation completes, compress the required production artifacts into single gzip-compressed tar archives to ensure high-speed transmission across network boundaries:",
        body_style
    ))
    
    cmd_box1 = [
        [Paragraph(
            "<b>REM Step 1.1: Compress Installed VC Tools and Windows Kits into Archives</b><br/>"
            "tar -czf C:\\vc_tools.tar.gz -C \"C:\\Program Files (x86)\\Microsoft Visual Studio\\2022\\BuildTools\" VC<br/>"
            "tar -czf C:\\windows_kits.tar.gz -C \"C:\\Program Files (x86)\" \"Windows Kits\"<br/><br/>"
            "<b>REM Step 1.2: Transfer Over Direct LAN Cable to Linux Workstation</b><br/>"
            "scp C:\\vc_tools.tar.gz C:\\windows_kits.tar.gz nishusaini@192.168.254.10:/home/nishusaini/Downloads/",
            code_style
        )]
    ]
    t_cmd1 = Table(cmd_box1, colWidths=[504])
    t_cmd1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#EDF2F7")),
        ('BOX', (0,0), (-1,-1), 0.5, c_secondary),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_cmd1)
    story.append(Spacer(1, 8))

    story.append(Paragraph("Phase 2: RDP Ingestion & Extraction on Air-Gapped VDI (192.168.28.202)", sec_h2))
    story.append(Paragraph(
        "Inside the active Remmina RDP session, access the shared host directory (\\\\tsclient\\_home_nishusaini_Downloads) and stage the archives locally before unpacking directly into standard 64-bit program paths:",
        body_style
    ))
    
    cmd_box2 = [
        [Paragraph(
            "<b>REM Step 2.1: Stage Archives to Local C:\\ Drive</b><br/>"
            "copy \"\\\\tsclient\\_home_nishusaini_Downloads\\vc_tools.tar.gz\" \"C:\\\"<br/>"
            "copy \"\\\\tsclient\\_home_nishusaini_Downloads\\windows_kits.tar.gz\" \"C:\\\"<br/><br/>"
            "<b>REM Step 2.2: Extract to Official Microsoft Directory Trees</b><br/>"
            "mkdir \"C:\\Program Files (x86)\\Microsoft Visual Studio\\2022\\BuildTools\"<br/>"
            "tar -xzf C:\\vc_tools.tar.gz -C \"C:\\Program Files (x86)\\Microsoft Visual Studio\\2022\\BuildTools\"<br/>"
            "tar -xzf C:\\windows_kits.tar.gz -C \"C:\\Program Files (x86)\"",
            code_style
        )]
    ]
    t_cmd2 = Table(cmd_box2, colWidths=[504])
    t_cmd2.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#EDF2F7")),
        ('BOX', (0,0), (-1,-1), 0.5, c_secondary),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_cmd2)
    story.append(Spacer(1, 8))

    story.append(Paragraph("Phase 3: Environment Variable & Toolchain Binding", sec_h2))
    story.append(Paragraph(
        "MSVC link.exe and cl.exe operate completely portably without Windows registry bindings provided that PATH contains the binary path and LIB contains the library search paths for the Windows SDK and CRT. Persist these settings system-wide using setx /M:",
        body_style
    ))

    cmd_box3 = [
        [Paragraph(
            "<b>REM Step 3.1: Persist MSVC Toolchain Binary Path into System PATH</b><br/>"
            "setx /M PATH \"%PATH%;C:\\Program Files (x86)\\Microsoft Visual Studio\\2022\\BuildTools\\VC\\Tools\\MSVC\\14.52.37025\\bin\\Hostx64\\x64\"<br/><br/>"
            "<b>REM Step 3.2: Persist Library Search Path (LIB) for Windows SDK & Universal CRT</b><br/>"
            "setx /M LIB \"C:\\Program Files (x86)\\Microsoft Visual Studio\\2022\\BuildTools\\VC\\Tools\\MSVC\\14.52.37025\\lib\\x64;C:\\Program Files (x86)\\Windows Kits\\10\\Lib\\10.0.26100.0\\um\\x64;C:\\Program Files (x86)\\Windows Kits\\10\\Lib\\10.0.26100.0\\ucrt\\x64\"",
            code_style
        )]
    ]
    t_cmd3 = Table(cmd_box3, colWidths=[504])
    t_cmd3.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#EDF2F7")),
        ('BOX', (0,0), (-1,-1), 0.5, c_secondary),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_cmd3)
    story.append(Spacer(1, 10))

    # Section 5: Verification & Results
    story.append(Paragraph("5. Verification, Benchmark & Operational Sign-Off", sec_h1))
    
    verif_data = [
        [Paragraph("Audit Item", table_hdr), Paragraph("Command Executed", table_hdr), Paragraph("Observed Output / Status", table_hdr), Paragraph("Result", table_hdr)],
        [
            Paragraph("Rust Compiler Version", table_cell),
            Paragraph("rustc --version", table_cell_code),
            Paragraph("rustc 1.100.0 (1159e78c4 2025-09-14)", table_cell),
            Paragraph("PASS", ParagraphStyle('P1', parent=table_cell, textColor=c_green, fontName='Helvetica-Bold'))
        ],
        [
            Paragraph("Cargo Package Manager", table_cell),
            Paragraph("cargo --version", table_cell_code),
            Paragraph("cargo 1.100.0 (840b83a10 2025-07-30)", table_cell),
            Paragraph("PASS", ParagraphStyle('P2', parent=table_cell, textColor=c_green, fontName='Helvetica-Bold'))
        ],
        [
            Paragraph("MSVC Linker Location", table_cell),
            Paragraph("where link.exe", table_cell_code),
            Paragraph("...\\14.52.37025\\bin\\Hostx64\\x64\\link.exe", table_cell),
            Paragraph("PASS", ParagraphStyle('P3', parent=table_cell, textColor=c_green, fontName='Helvetica-Bold'))
        ],
        [
            Paragraph("MSVC C++ Compiler", table_cell),
            Paragraph("where cl.exe", table_cell_code),
            Paragraph("...\\14.52.37025\\bin\\Hostx64\\x64\\cl.exe", table_cell),
            Paragraph("PASS", ParagraphStyle('P4', parent=table_cell, textColor=c_green, fontName='Helvetica-Bold'))
        ],
        [
            Paragraph("End-to-End Build Test", table_cell),
            Paragraph("cargo build", table_cell_code),
            Paragraph("Finished dev profile in 1.54s (0 errors)", table_cell),
            Paragraph("PASS", ParagraphStyle('P5', parent=table_cell, textColor=c_green, fontName='Helvetica-Bold'))
        ],
        [
            Paragraph("Binary Execution Test", table_cell),
            Paragraph("cargo run", table_cell_code),
            Paragraph("Hello, world! (Exit Code: 0)", table_cell),
            Paragraph("PASS", ParagraphStyle('P6', parent=table_cell, textColor=c_green, fontName='Helvetica-Bold'))
        ],
    ]
    verif_table = Table(verif_data, colWidths=[105, 110, 239, 50])
    verif_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_primary),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOX', (0,0), (-1,-1), 0.5, c_border),
        ('INNERGRID', (0,0), (-1,-1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_bg]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(verif_table)
    story.append(Spacer(1, 10))

    # Sign-off box
    sign_data = [
        [
            Paragraph("<b>Lead Systems Engineer:</b> Nishu Saini (Tech ID: CISAI/827)<br/><b>Digital Signature:</b> Verified & Approved / Internal IT Operations<br/><b>Date:</b> November 18, 2026", table_cell),
            Paragraph("<b>Operational Status:</b> PRODUCTION READY<br/><b>Resolution State:</b> RESOLVED / TICKET CLOSED<br/><b>Target System:</b> 192.168.28.202 (janit_k)", table_cell)
        ]
    ]
    sign_table = Table(sign_data, colWidths=[252, 252])
    sign_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#EBF8FF")),
        ('BOX', (0,0), (-1,-1), 1, c_secondary),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(sign_table)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated SOP PDF at: {output_path}")

if __name__ == "__main__":
    create_sop_pdf(PDF_PATH)
    try:
        import shutil
        shutil.copy(PDF_PATH, DOWNLOAD_PATH)
        print(f"Copied SOP PDF to: {DOWNLOAD_PATH}")
    except Exception as e:
        print(f"Note: Could not copy to Downloads directly ({e}). PDF is ready at {PDF_PATH}")
