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
            self.drawString(45, 11 * inch - 30, "FARIDABAD DATACENTER: BMC & IPMI OUT-OF-BAND SETUP GUIDE")
            self.drawRightString(8.5 * inch - 45, 11 * inch - 30, "GIGABYTE SERVERS: dlnode7, dlnode8, dlnode9")
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.5)
            self.line(45, 11 * inch - 34, 8.5 * inch - 45, 11 * inch - 34)

        # Footer (all pages)
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.5)
        self.line(45, 36, 8.5 * inch - 45, 36)
        
        self.setFont("Helvetica", 8)
        self.drawString(45, 25, "Innspark Solutions | BMC Operations | Lead Engineer: Nishu Saini (with Vipin Venu)")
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
    
    PRIMARY = colors.HexColor("#742A2A")      # Deep Burgundy / Hardware Red
    SECONDARY = colors.HexColor("#9B2C2C")    # Crimson Accent
    DARK_TEXT = colors.HexColor("#2D3748")    # Charcoal body text
    MUTED_TEXT = colors.HexColor("#4A5568")   # Gray subtext
    BG_LIGHT = colors.HexColor("#FFF5F5")     # Soft rose tint background
    CODE_BG = colors.HexColor("#1A202C")      # Dark console background
    BORDER_COLOR = colors.HexColor("#FEB2B2")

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
        spaceBefore=6,
        spaceAfter=3,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        fontName='Helvetica',
        fontSize=7.4,
        leading=10.2,
        textColor=DARK_TEXT,
        spaceAfter=2.5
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
        fontSize=7,
        leading=9.5,
        textColor=DARK_TEXT
    )

    table_header = ParagraphStyle(
        'TableHeader',
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=9.8,
        textColor=colors.white
    )

    story = []

    # ==================== PAGE 1 ====================
    story.append(Paragraph("OUT-OF-BAND BMC / IPMI CONFIGURATION & HARDENING GUIDE", title_style))
    story.append(Paragraph("<b>Target Site:</b> Faridabad Datacenter &nbsp;|&nbsp; <b>Deployment Date:</b> November 19, 2026 &nbsp;|&nbsp; <b>Lead:</b> Nishu Saini &nbsp;|&nbsp; <b>Site Coordinator:</b> Vipin Venu", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=PRIMARY, spaceAfter=4))

    story.append(Paragraph("<b>Overview:</b> Standard operating procedure for configuring out-of-band management on the 3 enterprise <b>GIGABYTE Server Management (GSM / Aspeed AST2600 BMC)</b> motherboards on <b>dlnode7</b> (MZ93-FS0), <b>dlnode8</b> (MZ92-FS0), and <b>dlnode9</b> (MZ92-FS0). This guide establishes network isolation on <code>10.40.178.0/23</code>, standardized credentials (<code>admin / admin@123</code>), HTML5 virtual KVM console control, and sensor telemetry.", body_style))

    # Section 1: BMC IP & Credentials Matrix
    story.append(Paragraph("1. BMC Master Addressing & Hardware Matrix (Subnet: /23 | 255.255.254.0)", h1_style))
    matrix_data = [
        [Paragraph("<b>Server Hostname</b>", table_header),
         Paragraph("<b>Server Model & Board</b>", table_header),
         Paragraph("<b>BMC Physical Port</b>", table_header),
         Paragraph("<b>BMC IP (/23)</b>", table_header),
         Paragraph("<b>Gateway</b>", table_header),
         Paragraph("<b>User / Password</b>", table_header)],
        
        [Paragraph("<b>dlnode7</b>", table_cell),
         Paragraph("GIGABYTE R283-Z90<br/>Board: MZ93-FS0 (AMD 9004)", table_cell),
         Paragraph("Dedicated BMC RJ45 (Rear MLAN)", table_cell),
         Paragraph("<b>10.40.178.13/23</b>", table_cell),
         Paragraph("10.40.178.1", table_cell),
         Paragraph("admin / admin@123", table_cell)],

        [Paragraph("<b>dlnode8</b>", table_cell),
         Paragraph("GIGABYTE R282-Z90<br/>Board: MZ92-FS0 (AMD 7003)", table_cell),
         Paragraph("Dedicated BMC RJ45 (Rear MLAN)", table_cell),
         Paragraph("<b>10.40.178.14/23</b>", table_cell),
         Paragraph("10.40.178.1", table_cell),
         Paragraph("admin / admin@123", table_cell)],

        [Paragraph("<b>dlnode9</b>", table_cell),
         Paragraph("GIGABYTE R282-Z90<br/>Board: MZ92-FS0 (AMD 7763)", table_cell),
         Paragraph("Dedicated BMC RJ45 (Rear MLAN)", table_cell),
         Paragraph("<b>10.40.178.15/23</b>", table_cell),
         Paragraph("10.40.178.1", table_cell),
         Paragraph("admin / admin@123", table_cell)]
    ]

    t_matrix = Table(matrix_data, colWidths=[65, 125, 115, 80, 55, 82])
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

    # Section 2: Physical Cabling & Port Rules
    story.append(Paragraph("2. Physical Port Identification on GIGABYTE Chassis", h1_style))
    story.append(Paragraph("• <b>Rear Dedicated MLAN Port:</b> On GIGABYTE R283/R282 chassis, plug Cat6 cables into the dedicated <b>MLAN RJ45 port</b> located above the USB ports on the rear I/O panel. Do <u>NOT</u> plug into the Intel I350 onboard Gigabit ports (Port 0: 74:56:3c:0e:85:7d).<br/>"
                           "• <b>Switch Allocation:</b> Connect directly to the Out-of-Band Management Switch segment for VLAN <code>10.40.178.0/23</code>.<br/>"
                           "• <b>LED Verification:</b> Confirm solid green Link LED and flashing amber Activity LED on the MLAN interface.", body_style))
    story.append(Spacer(1, 3))

    # Section 3: Fast-Track Configuration via ipmitool
    story.append(Paragraph("3. Fast-Track CLI Setup via ipmitool (Without BIOS Reboots)", h1_style))
    story.append(Paragraph("Configure static network addressing, gateway, user creation, and password enforcement in 10 seconds directly from the Proxmox Linux terminal:", body_style))

    bmc_code = """# 1. Install ipmitool package on host:
apt update && apt install -y ipmitool

# -------------------------------------------------------------
# EXECUTE ON dlnode7 (GIGABYTE R283 | IP: 10.40.178.13/23 | User: admin | Pass: admin@123):
# -------------------------------------------------------------
ipmitool lan set 1 ipsrc static
ipmitool lan set 1 ipaddr 10.40.178.13
ipmitool lan set 1 netmask 255.255.254.0
ipmitool lan set 1 defgw ipaddr 10.40.178.1
ipmitool user set name 2 admin
ipmitool user set password 2 admin@123
ipmitool user enable 2
ipmitool channel setaccess 1 2 link=on ipmi=on callin=on privilege=4

# -------------------------------------------------------------
# EXECUTE ON dlnode8 (GIGABYTE R282 | IP: 10.40.178.14/23 | User: admin | Pass: admin@123):
# -------------------------------------------------------------
ipmitool lan set 1 ipsrc static
ipmitool lan set 1 ipaddr 10.40.178.14
ipmitool lan set 1 netmask 255.255.254.0
ipmitool lan set 1 defgw ipaddr 10.40.178.1
ipmitool user set name 2 admin
ipmitool user set password 2 admin@123
ipmitool user enable 2
ipmitool channel setaccess 1 2 link=on ipmi=on callin=on privilege=4

# -------------------------------------------------------------
# EXECUTE ON dlnode9 (GIGABYTE R282 | IP: 10.40.178.15/23 | User: admin | Pass: admin@123):
# -------------------------------------------------------------
ipmitool lan set 1 ipsrc static
ipmitool lan set 1 ipaddr 10.40.178.15
ipmitool lan set 1 netmask 255.255.254.0
ipmitool lan set 1 defgw ipaddr 10.40.178.1
ipmitool user set name 2 admin
ipmitool user set password 2 admin@123
ipmitool user enable 2
ipmitool channel setaccess 1 2 link=on ipmi=on callin=on privilege=4"""

    t_bmc = Table([[Paragraph(bmc_code.replace('\n', '<br/>'), code_style)]], colWidths=[522])
    t_bmc.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), CODE_BG),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_bmc)

    # Force PageBreak to start Page 2 cleanly
    story.append(PageBreak())

    # ==================== PAGE 2 ====================
    story.append(Paragraph("4. Verification, Diagnostics & Health Telemetry Commands", h1_style))
    story.append(Paragraph("Run these diagnostic commands on each host to verify BMC health, sensor readings, and network reachability:", body_style))

    diag_code = """# 1. Print current BMC network configuration:
ipmitool lan print 1

# 2. Check server chassis power status:
ipmitool chassis power status

# 3. Read hardware thermal sensors & fan RPMs (EPYC temperatures):
ipmitool sdr type Temperature
ipmitool sdr type Fan

# 4. View System Event Log (SEL) for hardware faults:
ipmitool sel elist

# 5. Remote IPMI command testing from admin laptop:
ipmitool -I lanplus -H 10.40.178.13 -U admin -P admin@123 chassis power status"""

    t_diag = Table([[Paragraph(diag_code.replace('\n', '<br/>'), code_style)]], colWidths=[522])
    t_diag.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), CODE_BG),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_diag)
    story.append(Spacer(1, 3))

    # Section 5: GIGABYTE BIOS Fallback Setup
    story.append(Paragraph("5. GIGABYTE BIOS / UEFI Setup Fallback (Crash Cart Setup)", h1_style))
    story.append(Paragraph("If a server has no OS installed yet, configure the BMC via monitor and keyboard:<br/>"
                           "1. Power on the GIGABYTE server and press <b>[Del]</b> during POST to enter Aptio BIOS Setup.<br/>"
                           "2. Navigate to <b>Server Mgmt $\rightarrow$ BMC Network Configuration</b>.<br/>"
                           "3. Set <b>Configuration Address source:</b> <code>Static</code>.<br/>"
                           "4. Enter <b>Station IP address:</b> <code>10.40.178.1x</code> | <b>Subnet mask:</b> <code>255.255.254.0</code> | <b>Router IP:</b> <code>10.40.178.1</code>.<br/>"
                           "5. Set <b>NC-SI / Dedicated LAN:</b> Select <code>Dedicated</code>.<br/>"
                           "6. Navigate to <b>User Configuration:</b> User <code>admin</code> $\rightarrow$ Change Password to <code>admin@123</code>.<br/>"
                           "7. Press <b>[F4]</b> to Save & Exit.", body_style))
    story.append(Spacer(1, 3))

    # Section 6: Acceptance Checklist
    story.append(Paragraph("6. BMC On-Site Acceptance Checklist", h1_style))
    test_data = [
        [Paragraph("<b>Target Node</b>", table_header), Paragraph("<b>Web Console URL</b>", table_header), Paragraph("<b>Credentials</b>", table_header), Paragraph("<b>KVM / Power Check</b>", table_header), Paragraph("<b>Sign-off</b>", table_header)],
        [Paragraph("<b>dlnode7</b>", table_cell), Paragraph("https://10.40.178.13", table_cell), Paragraph("admin / admin@123", table_cell), Paragraph("HTML5 Console & Virtual Media OK", table_cell), Paragraph("[ &nbsp; ] Pass", table_cell)],
        [Paragraph("<b>dlnode8</b>", table_cell), Paragraph("https://10.40.178.14", table_cell), Paragraph("admin / admin@123", table_cell), Paragraph("HTML5 Console & Virtual Media OK", table_cell), Paragraph("[ &nbsp; ] Pass", table_cell)],
        [Paragraph("<b>dlnode9</b>", table_cell), Paragraph("https://10.40.178.15", table_cell), Paragraph("admin / admin@123", table_cell), Paragraph("HTML5 Console & Virtual Media OK", table_cell), Paragraph("[ &nbsp; ] Pass", table_cell)]
    ]
    t_test = Table(test_data, colWidths=[65, 125, 105, 150, 77])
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

    # Sign-off Block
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
    print(f"BMC PDF successfully generated: {filename}")

if __name__ == '__main__':
    output_path = "/home/nishusaini/Desktop/Innspark/Palo Alto Firewall /Faridabad_BMC_Setup_Guide.pdf"
    build_pdf(output_path)
