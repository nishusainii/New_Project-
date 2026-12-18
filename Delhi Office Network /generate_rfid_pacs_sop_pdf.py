#!/usr/bin/env python3
"""
Enterprise Standard Operating Procedure (SOP) PDF Generator
Title: RFID Physical Access Control System (PACS) Administration & Incident Management SOP
Author: Nishu Saini (Tech ID: CISAI/827)
"""

import os
import sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

PDF_PATH = "/home/nishusaini/Desktop/Innspark/Delhi Office Network /RFID_Access_Control_System_Administration_SOP.pdf"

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
            self.drawString(54, 750, "SOP: Enterprise RFID Access Control System Administration & Lifecycle")
            self.drawRightString(612 - 54, 750, "Innspark / CISAI Physical Security")
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.5)
            self.line(54, 744, 612 - 54, 744)

        # Footer (All pages)
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.5)
        self.line(54, 45, 612 - 54, 45)
        
        self.drawString(54, 32, "Internal IT Infrastructure & Facility SOP | Prepared By: Nishu Saini (CISAI/827)")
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
        fontSize=12.5,
        leading=16,
        textColor=colors.HexColor('#1A365D'),
        spaceBefore=11,
        spaceAfter=5,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13.5,
        textColor=colors.HexColor('#2D3748'),
        spaceBefore=7,
        spaceAfter=3,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.8,
        leading=12.5,
        textColor=colors.HexColor('#2D3748'),
        spaceAfter=5
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=body_style,
        leftIndent=14,
        firstLineIndent=-10,
        spaceAfter=3.5
    )

    code_style = ParagraphStyle(
        'Code_Custom',
        parent=styles['Code'],
        fontName='Courier',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#1A202C'),
        backColor=colors.HexColor('#EDF2F7'),
        borderPadding=(4, 6, 4, 6),
        spaceBefore=3,
        spaceAfter=5,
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
        borderPadding=(5, 7, 5, 7),
        spaceBefore=3,
        spaceAfter=6
    )

    story = []

    # Title & Metadata
    story.append(Paragraph("STANDARD OPERATING PROCEDURE (SOP)", title_style))
    story.append(Paragraph("RFID Physical Access Control System (PACS) Administration & Incident Management", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#1A365D'), spaceAfter=10))

    meta_data = [
        [
            Paragraph("<b>Document ID:</b> SOP-PACS-2026-092", body_style),
            Paragraph("<b>Operational Facility:</b> Delhi Office (Defence Colony)", body_style)
        ],
        [
            Paragraph("<b>Author / Lead:</b> Nishu Saini (CISAI/827)", body_style),
            Paragraph("<b>Approving Authority:</b> Sushant Rawat (Administration Lead)", body_style)
        ],
        [
            Paragraph("<b>Department:</b> IT Infrastructure & Physical Security", body_style),
            Paragraph("<b>Classification:</b> Operational Standard / Security Policy", body_style)
        ],
        [
            Paragraph("<b>Initial Execution:</b> 16-Nov-2026 (Milestone)", body_style),
            Paragraph("<b>Target Audience:</b> IT Engineers & Facility Admins", body_style)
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
    story.append(Spacer(1, 8))

    # Section 1: Purpose & Governance Framework
    story.append(Paragraph("1. Purpose, Scope & Governance Gateway", h1_style))
    story.append(Paragraph(
        "This Standard Operating Procedure (SOP) defines the operational and administrative controls for the corporate "
        "RFID Physical Access Control System (PACS). It governs cardholder onboarding, credential provisioning, access modification, "
        "lost-card incident response (blacklisting), temporary badge issuance, real-time event log auditing, and hardware controller synchronization.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Mandatory Authorization Rule:</b> Under no circumstances may an IT engineer enroll a new badge, elevate door privileges, "
        "or issue a temporary access card without prior written or verified ticket clearance from <b>Mr. Sushant Rawat</b> (Administration & Facilities Lead). "
        "Every change must be cross-referenced with a valid employee profile and logged in IT ticketing.",
        callout_style
    ))

    # Section 2: Architecture Overview
    story.append(Paragraph("2. System Architecture & Credential Flow", h1_style))
    story.append(Paragraph(
        "The physical access infrastructure operates on a distributed edge architecture to ensure uninterrupted door operation even during network interruptions:",
        body_style
    ))
    story.append(Paragraph("- <b>Edge Layer (Readers & Locks):</b> 13.56 MHz Mifare or 125 kHz Proximity RFID readers interfaced with electromagnetic door locks (maglocks) and exit sensors via Wiegand/OSDP buses.", bullet_style))
    story.append(Paragraph("- <b>Controller Layer:</b> IP-connected multi-door access controllers residing on the local management subnet, storing active credential whitelists and offline event buffers in local non-volatile flash memory.", bullet_style))
    story.append(Paragraph("- <b>Management & Database Layer:</b> Centralized PACS server hosting cardholder metadata, Role-Based Access Control (RBAC) groups, time zones, and centralized transaction audit tables.", bullet_style))
    story.append(Spacer(1, 4))

    # Section 3: Procedures
    story.append(Paragraph("3. Operational Procedures", h1_style))

    # 3.1
    story.append(Paragraph("Procedure A: New Employee RFID Onboarding & Credential Assignment", h2_style))
    story.append(Paragraph("1. Receive onboarding clearance, official employee name, and Tech ID / Employee ID from Mr. Sushant Rawat.", bullet_style))
    story.append(Paragraph("2. Log into the PACS Management Web Console using administrative credentials.", bullet_style))
    story.append(Paragraph("3. Navigate to <b>Personnel &gt; Cardholders &gt; Add User</b>. Input Full Name, Tech ID, Email, and Department.", bullet_style))
    story.append(Paragraph("4. <b>Card Enrollment:</b> Place the physical RFID card on the desktop USB enrollment reader to auto-capture the Hex/Decimal Card Serial Number (CSN/UID). Alternatively, enter the printed serial number manually.", bullet_style))
    story.append(Paragraph("5. <b>Access Level Assignment:</b> Link the cardholder to the designated Access Group (e.g. <i>Delhi Office General Staff</i>) and configure the operational time schedule (e.g. <i>Standard Office Hours: 08:30 - 19:30</i>).", bullet_style))
    story.append(Paragraph("6. <b>Hardware Synchronization:</b> Execute <b>Sync / Download to Controllers</b> to commit the new cardholder token to the edge controller memory.", bullet_style))
    story.append(Paragraph("7. <b>Physical Verification:</b> Accompany user to the perimeter reader; confirm green LED indication, relay trip, and verify an <i>Access Granted</i> entry appears in live event logs.", bullet_style))

    # 3.2
    story.append(Paragraph("Procedure B: Lost Card Incident Response & Access Revocation (Reference: Ticket 2026110236)", h2_style))
    story.append(Paragraph(
        "Upon report of a misplaced or lost ID badge (e.g. Ms. Meera Ramanan), immediate de-provisioning must be executed within 15 minutes to prevent unauthorized physical ingress:",
        body_style
    ))
    story.append(Paragraph("1. Open PACS console &gt; <b>Personnel &gt; Cardholders</b>. Search by employee name or Tech ID.", bullet_style))
    story.append(Paragraph("2. Select the misplaced badge record and immediately toggle card status to <b>Blacklisted / Revoked</b>.", bullet_style))
    story.append(Paragraph("3. Unbind the compromised card CSN from all active door perimeter groups.", bullet_style))
    story.append(Paragraph("4. Execute a <b>Priority Sync</b> to all door controllers to purge the compromised token from edge controller whitelists.", bullet_style))
    story.append(Paragraph("5. Document the revocation action in the corresponding GLPI service ticket.", bullet_style))

    # 3.3
    story.append(Paragraph("Procedure C: Temporary Access Badge Issuance & Tracking", h2_style))
    story.append(Paragraph("1. Retrieve an unassigned temporary card from the secure IT badge inventory.", bullet_style))
    story.append(Paragraph("2. In the cardholder profile, click <b>Add Secondary / Temporary Card</b> and enroll the temporary card's CSN.", bullet_style))
    story.append(Paragraph("3. Configure a temporary validity expiration date (typically 3 to 7 business days pending permanent card re-issue).", bullet_style))
    story.append(Paragraph("4. Sync controllers, verify physical tap-test at the door, and hand over the badge to the employee.", bullet_style))

    # 3.4
    story.append(Paragraph("Procedure D: Real-Time Event Monitoring & Audit Log Inspection", h2_style))
    story.append(Paragraph("1. Navigate to <b>Monitoring &gt; Real-Time Transactions</b> to view live ingress/egress events across all facility doors.", bullet_style))
    story.append(Paragraph("2. To generate an audit report: Navigate to <b>Reports &gt; Transaction History</b>.", bullet_style))
    story.append(Paragraph("3. Filter by Date-Time Range, Door Name (e.g. Main Entrance, 1st Floor, Server Room), or User Name.", bullet_style))
    story.append(Paragraph("4. Audit event status indicators: <i>Access Granted</i> (Normal entry), <i>Access Denied: Invalid Card</i> (Unregistered/Blacklisted token), <i>Access Denied: Schedule Mismatch</i> (Attempt outside authorized hours).", bullet_style))
    story.append(Paragraph("5. Export audit report in CSV format for security review, compliance records, or SIEM log archiving.", bullet_style))
    story.append(Spacer(1, 4))

    # Section 4: Troubleshooting Matrix
    story.append(Paragraph("4. Diagnostic & Troubleshooting Reference", h1_style))

    trouble_data = [
        [
            Paragraph("<b>Observed Fault / Event</b>", body_style),
            Paragraph("<b>Probable Root Cause</b>", body_style),
            Paragraph("<b>Standard Corrective Action</b>", body_style)
        ],
        [
            Paragraph("Card swiped; reader emits double-beep with continuous red LED.", body_style),
            Paragraph("Card CSN is not enrolled, blacklisted, or controller whitelist was not synchronized.", body_style),
            Paragraph("Check live log for error code; verify CSN registration and re-trigger Controller Sync.", body_style)
        ],
        [
            Paragraph("Access Denied: Invalid Time Zone error in logs.", body_style),
            Paragraph("Cardholder attempting entry outside configured shift hours (e.g. weekend or late night).", body_style),
            Paragraph("If work authorized, update assigned Time Schedule in user profile upon manager approval.", body_style)
        ],
        [
            Paragraph("Door does not unlock despite 'Access Granted' log entry.", body_style),
            Paragraph("Controller relay failure, loose 12V/24V power to electromagnetic lock, or stuck door strike.", body_style),
            Paragraph("Inspect controller relay wiring, measure voltage across lock terminals, test manual exit button.", body_style)
        ],
        [
            Paragraph("Door Forced Open alarm triggered continuously.", body_style),
            Paragraph("Door frame reed sensor / magnetic contact misaligned or door left propped open.", body_style),
            Paragraph("Inspect physical door closer, align magnetic contact sensor, clear obstruction.", body_style)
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
    story.append(Spacer(1, 8))

    # Section 5: Sign-off & Audit Log
    story.append(Paragraph("5. Operational Sign-Off & Maintenance Record", h1_style))
    sign_data = [
        [
            Paragraph("<b>SOP Author:</b> Nishu Saini (Tech ID: CISAI/827)", body_style),
            Paragraph("<b>Approval Lead:</b> Sushant Rawat", body_style),
            Paragraph("<b>Review Cycle:</b> Bi-Annual / Post-Incident", body_style)
        ],
        [
            Paragraph("<b>First Implementation:</b> 16-Nov-2026", body_style),
            Paragraph("<b>Reference Case:</b> Ticket 2026110236 (M. Ramanan)", body_style),
            Paragraph("<b>System Status:</b> Operational & Verified", body_style)
        ]
    ]
    sign_table = Table(sign_data, colWidths=[170, 170, 164])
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
    print(f"[+] Successfully generated RFID SOP PDF at: {PDF_PATH}")

if __name__ == "__main__":
    build_pdf()

