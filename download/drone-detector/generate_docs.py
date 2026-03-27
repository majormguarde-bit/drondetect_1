#!/usr/bin/env python3
"""
Генерация технической документации проекта Drone Detector
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm, mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, Preformatted, KeepTogether
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
import os

# Регистрация шрифтов
pdfmetrics.registerFont(TTFont('SimHei', '/usr/share/fonts/truetype/chinese/SimHei.ttf'))
pdfmetrics.registerFont(TTFont('Times New Roman', '/usr/share/fonts/truetype/english/Times-New-Roman.ttf'))
pdfmetrics.registerFont(TTFont('DejaVuSans', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'))
registerFontFamily('Times New Roman', normal='Times New Roman', bold='Times New Roman')
registerFontFamily('SimHei', normal='SimHei', bold='SimHei')

# Создание документа
doc = SimpleDocTemplate(
    '/home/z/my-project/download/drone-detector/docs/drone_detector_guide.pdf',
    pagesize=A4,
    leftMargin=2*cm,
    rightMargin=2*cm,
    topMargin=2*cm,
    bottomMargin=2*cm,
    title='Drone Detector Technical Guide',
    author='Z.ai',
    creator='Z.ai',
    subject='Technical documentation for Raspberry Pi SDR-based drone detection system'
)

# Стили
styles = getSampleStyleSheet()

# Заголовок документа
cover_title = ParagraphStyle(
    name='CoverTitle',
    fontName='Times New Roman',
    fontSize=36,
    leading=44,
    alignment=TA_CENTER,
    spaceAfter=20
)

cover_subtitle = ParagraphStyle(
    name='CoverSubtitle',
    fontName='Times New Roman',
    fontSize=18,
    leading=24,
    alignment=TA_CENTER,
    spaceAfter=30
)

h1_style = ParagraphStyle(
    name='H1Style',
    fontName='Times New Roman',
    fontSize=18,
    leading=24,
    alignment=TA_LEFT,
    spaceAfter=12,
    spaceBefore=18,
    textColor=colors.HexColor('#1a1a2e')
)

h2_style = ParagraphStyle(
    name='H2Style',
    fontName='Times New Roman',
    fontSize=14,
    leading=20,
    alignment=TA_LEFT,
    spaceAfter=10,
    spaceBefore=14,
    textColor=colors.HexColor('#16213e')
)

h3_style = ParagraphStyle(
    name='H3Style',
    fontName='Times New Roman',
    fontSize=12,
    leading=16,
    alignment=TA_LEFT,
    spaceAfter=8,
    spaceBefore=10,
    textColor=colors.HexColor('#0f3460')
)

body_style = ParagraphStyle(
    name='BodyStyle',
    fontName='Times New Roman',
    fontSize=10.5,
    leading=16,
    alignment=TA_JUSTIFY,
    spaceAfter=8,
    firstLineIndent=0.5*cm
)

body_ru_style = ParagraphStyle(
    name='BodyRuStyle',
    fontName='SimHei',
    fontSize=10.5,
    leading=16,
    alignment=TA_LEFT,
    spaceAfter=8,
    wordWrap='CJK'
)

code_style = ParagraphStyle(
    name='CodeStyle',
    fontName='DejaVuSans',
    fontSize=8,
    leading=11,
    alignment=TA_LEFT,
    spaceAfter=6,
    leftIndent=10,
    rightIndent=10,
    backColor=colors.HexColor('#f5f5f5')
)

table_header_style = ParagraphStyle(
    name='TableHeader',
    fontName='Times New Roman',
    fontSize=10,
    leading=14,
    alignment=TA_CENTER,
    textColor=colors.white
)

table_cell_style = ParagraphStyle(
    name='TableCell',
    fontName='Times New Roman',
    fontSize=9,
    leading=13,
    alignment=TA_CENTER
)

table_cell_left = ParagraphStyle(
    name='TableCellLeft',
    fontName='Times New Roman',
    fontSize=9,
    leading=13,
    alignment=TA_LEFT
)

caption_style = ParagraphStyle(
    name='Caption',
    fontName='Times New Roman',
    fontSize=9,
    leading=12,
    alignment=TA_CENTER,
    spaceBefore=6,
    spaceAfter=12,
    textColor=colors.HexColor('#666666')
)

story = []

# ===============================================
# ТИТУЛЬНАЯ СТРАНИЦА
# ===============================================
story.append(Spacer(1, 80))
story.append(Paragraph('<b>DRONE DETECTOR</b>', cover_title))
story.append(Paragraph('Technical Implementation Guide', cover_subtitle))
story.append(Spacer(1, 30))
story.append(Paragraph('Raspberry Pi + RTL-SDR Based', cover_subtitle))
story.append(Paragraph('Drone Signal Detection System', cover_subtitle))
story.append(Spacer(1, 60))
story.append(Paragraph('Version 1.0', ParagraphStyle(
    name='Version',
    fontName='Times New Roman',
    fontSize=14,
    alignment=TA_CENTER
)))
story.append(Spacer(1, 20))
story.append(Paragraph('2024', ParagraphStyle(
    name='Year',
    fontName='Times New Roman',
    fontSize=14,
    alignment=TA_CENTER
)))
story.append(PageBreak())

# ===============================================
# ОГЛАВЛЕНИЕ
# ===============================================
story.append(Paragraph('<b>Contents</b>', h1_style))
story.append(Spacer(1, 12))

toc_items = [
    ('1. Project Overview', '3'),
    ('2. Hardware Components', '4'),
    ('3. Connection Diagram', '5'),
    ('4. Software Architecture', '6'),
    ('5. Installation Guide', '7'),
    ('6. Configuration', '9'),
    ('7. API Reference', '10'),
    ('8. Troubleshooting', '11'),
]

for item, page in toc_items:
    story.append(Paragraph(f'{item} {"." * 60} {page}', body_style))

story.append(PageBreak())

# ===============================================
# 1. PROJECT OVERVIEW
# ===============================================
story.append(Paragraph('<b>1. Project Overview</b>', h1_style))
story.append(Spacer(1, 12))

story.append(Paragraph('<b>1.1 Purpose</b>', h2_style))
story.append(Paragraph(
    'This project implements a passive drone detection system using Software Defined Radio (SDR) '
    'technology. The system monitors radio frequency bands commonly used by consumer and professional '
    'drones, analyzing signal patterns to identify and classify potential drone activity in the monitored area. '
    'The detection is entirely passive, meaning it only receives signals without transmitting any RF energy, '
    'making it suitable for various security and monitoring applications.',
    body_style
))

story.append(Paragraph('<b>1.2 Key Features</b>', h2_style))

features_data = [
    [Paragraph('<b>Feature</b>', table_header_style), Paragraph('<b>Description</b>', table_header_style)],
    [Paragraph('Multi-band Monitoring', table_cell_left), Paragraph('Scans 433 MHz, 868 MHz, 2.4 GHz, 5.8 GHz bands', table_cell_left)],
    [Paragraph('Real-time Detection', table_cell_left), Paragraph('Identifies drone signals within 500ms', table_cell_left)],
    [Paragraph('Web Dashboard', table_cell_left), Paragraph('Browser-based monitoring interface', table_cell_left)],
    [Paragraph('REST API', table_cell_left), Paragraph('Full programmatic access to detection data', table_cell_left)],
    [Paragraph('Signal Analysis', table_cell_left), Paragraph('FFT-based spectrum analysis with peak detection', table_cell_left)],
    [Paragraph('Automatic Logging', table_cell_left), Paragraph('All detections saved to JSON files', table_cell_left)],
]

features_table = Table(features_data, colWidths=[4*cm, 10*cm])
features_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E79')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('BACKGROUND', (0, 1), (-1, -1), colors.white),
    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ('TOPPADDING', (0, 0), (-1, -1), 6),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
]))
story.append(Spacer(1, 12))
story.append(features_table)
story.append(Paragraph('<i>Table 1: Key features of the drone detection system</i>', caption_style))

story.append(Paragraph('<b>1.3 Detection Range</b>', h2_style))
story.append(Paragraph(
    'The detection range depends on multiple factors including antenna quality, environmental conditions, '
    'and the transmission power of the drone being detected. Under optimal conditions with a quality antenna '
    'and line-of-sight, the system can detect drone control signals at distances up to 2-3 kilometers. '
    'FPV video transmitters operating at 5.8 GHz typically have shorter detection ranges of 1-2 km due to '
    'higher frequency attenuation. Urban environments with significant RF interference will reduce these ranges.',
    body_style
))

story.append(PageBreak())

# ===============================================
# 2. HARDWARE COMPONENTS
# ===============================================
story.append(Paragraph('<b>2. Hardware Components</b>', h1_style))
story.append(Spacer(1, 12))

story.append(Paragraph('<b>2.1 Required Components</b>', h2_style))

hw_data = [
    [Paragraph('<b>Component</b>', table_header_style), 
     Paragraph('<b>Model/Spec</b>', table_header_style), 
     Paragraph('<b>Price</b>', table_header_style),
     Paragraph('<b>Purpose</b>', table_header_style)],
    [Paragraph('Raspberry Pi', table_cell_left), 
     Paragraph('Pi 4 Model B (4GB)', table_cell_left), 
     Paragraph('$55', table_cell_style),
     Paragraph('Main processing unit', table_cell_left)],
    [Paragraph('SDR Receiver', table_cell_left), 
     Paragraph('RTL-SDR v3 / HackRF One', table_cell_left), 
     Paragraph('$25-300', table_cell_style),
     Paragraph('RF signal reception', table_cell_left)],
    [Paragraph('Antenna', table_cell_left), 
     Paragraph('Telescopic / Discone', table_cell_left), 
     Paragraph('$10-50', table_cell_style),
     Paragraph('Signal capture', table_cell_left)],
    [Paragraph('Power Supply', table_cell_left), 
     Paragraph('5V 3A USB-C', table_cell_left), 
     Paragraph('$10', table_cell_style),
     Paragraph('Power delivery', table_cell_left)],
    [Paragraph('SD Card', table_cell_left), 
     Paragraph('32GB Class 10', table_cell_left), 
     Paragraph('$10', table_cell_style),
     Paragraph('OS and data storage', table_cell_left)],
    [Paragraph('Case', table_cell_left), 
     Paragraph('Plastic/Aluminum', table_cell_left), 
     Paragraph('$10-25', table_cell_style),
     Paragraph('Protection', table_cell_left)],
]

hw_table = Table(hw_data, colWidths=[3.5*cm, 4*cm, 2*cm, 4.5*cm])
hw_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E79')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('BACKGROUND', (0, 1), (-1, 1), colors.white),
    ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 3), (-1, 3), colors.white),
    ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 5), (-1, 5), colors.white),
    ('BACKGROUND', (0, 6), (-1, 6), colors.HexColor('#F5F5F5')),
    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('LEFTPADDING', (0, 0), (-1, -1), 6),
    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ('TOPPADDING', (0, 0), (-1, -1), 5),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
]))
story.append(Spacer(1, 12))
story.append(hw_table)
story.append(Paragraph('<i>Table 2: Required hardware components</i>', caption_style))

story.append(Paragraph('<b>2.2 SDR Receiver Comparison</b>', h2_style))
story.append(Paragraph(
    'The choice of SDR receiver significantly impacts the system capabilities. RTL-SDR v3 offers excellent '
    'value for monitoring frequencies up to 1.7 GHz, covering most control link frequencies. For 2.4 GHz and '
    '5.8 GHz monitoring, a HackRF One or similar wideband receiver is required. The following comparison '
    'helps in selecting the appropriate receiver based on your requirements.',
    body_style
))

sdr_data = [
    [Paragraph('<b>Feature</b>', table_header_style), 
     Paragraph('<b>RTL-SDR v3</b>', table_header_style), 
     Paragraph('<b>HackRF One</b>', table_header_style)],
    [Paragraph('Frequency Range', table_cell_left), 
     Paragraph('24 - 1766 MHz', table_cell_left), 
     Paragraph('1 - 6000 MHz', table_cell_left)],
    [Paragraph('Bandwidth', table_cell_left), 
     Paragraph('2.4 MHz', table_cell_left), 
     Paragraph('20 MHz', table_cell_left)],
    [Paragraph('Price', table_cell_left), 
     Paragraph('$25', table_cell_left), 
     Paragraph('$300', table_cell_left)],
    [Paragraph('5.8 GHz Support', table_cell_left), 
     Paragraph('No', table_cell_left), 
     Paragraph('Yes', table_cell_left)],
    [Paragraph('TX Capability', table_cell_left), 
     Paragraph('No', table_cell_left), 
     Paragraph('Yes', table_cell_left)],
]

sdr_table = Table(sdr_data, colWidths=[4*cm, 5*cm, 5*cm])
sdr_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E79')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('BACKGROUND', (0, 1), (-1, 1), colors.white),
    ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 3), (-1, 3), colors.white),
    ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 5), (-1, 5), colors.white),
    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ('RIGHTPADDING', (0, 0), (-1, -1), 8),
]))
story.append(Spacer(1, 12))
story.append(sdr_table)
story.append(Paragraph('<i>Table 3: SDR receiver comparison</i>', caption_style))

story.append(PageBreak())

# ===============================================
# 3. CONNECTION DIAGRAM
# ===============================================
story.append(Paragraph('<b>3. Connection Diagram</b>', h1_style))
story.append(Spacer(1, 12))

story.append(Paragraph('<b>3.1 System Block Diagram</b>', h2_style))
story.append(Paragraph(
    'The system architecture follows a straightforward signal flow from antenna through the SDR receiver '
    'to the Raspberry Pi for processing. The processed data is then made available through the web interface '
    'and API endpoints. The following diagram illustrates the complete signal chain.',
    body_style
))

# Блок-схема системы (ASCII)
diagram_text = '''
┌─────────────────────────────────────────────────────────────────────────────┐
│                        DRONE DETECTOR SYSTEM                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ┌──────────┐      ┌──────────────┐      ┌─────────────────────────────┐  │
│   │ ANTENNA  │─────▶│  RTL-SDR     │─────▶│     RASPBERRY PI 4          │  │
│   │          │      │  RECEIVER    │      │                             │  │
│   │ 433 MHz  │      │              │      │  ┌───────────────────────┐  │  │
│   │ 868 MHz  │      │  USB         │      │  │ drone_detector.py     │  │  │
│   │ 2.4 GHz  │      │  Interface   │      │  │ - Signal Analysis     │  │  │
│   │ 5.8 GHz  │      │              │      │  │ - Peak Detection      │  │  │
│   └──────────┘      └──────────────┘      │  │ - Classification      │  │  │
│                                             │  └───────────────────────┘  │  │
│                                             │             │               │  │
│                                             │             ▼               │  │
│                                             │  ┌───────────────────────┐  │  │
│                                             │  │ web_server.py         │  │  │
│                                             │  │ - REST API            │  │  │
│                                             │  │ - Dashboard           │  │  │
│                                             │  │ - WebSocket           │  │  │
│                                             │  └───────────────────────┘  │  │
│                                             └───────────────┬─────────────┘  │
│                                                             │                │
│                                                             ▼                │
│                                             ┌─────────────────────────────┐   │
│                                             │     NETWORK INTERFACE       │   │
│                                             │     HTTP :80 / :8080        │   │
│                                             └─────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
'''

story.append(Spacer(1, 12))
story.append(Preformatted(diagram_text, code_style))

story.append(Paragraph('<b>3.2 Physical Connections</b>', h2_style))

conn_data = [
    [Paragraph('<b>Connection</b>', table_header_style), 
     Paragraph('<b>From</b>', table_header_style), 
     Paragraph('<b>To</b>', table_header_style),
     Paragraph('<b>Interface</b>', table_header_style)],
    [Paragraph('RF Signal', table_cell_left), 
     Paragraph('Antenna', table_cell_left), 
     Paragraph('RTL-SDR', table_cell_left),
     Paragraph('MCX/SMA Connector', table_cell_left)],
    [Paragraph('USB Data', table_cell_left), 
     Paragraph('RTL-SDR', table_cell_left), 
     Paragraph('Raspberry Pi', table_cell_left),
     Paragraph('USB 2.0', table_cell_left)],
    [Paragraph('Power', table_cell_left), 
     Paragraph('USB-C PSU', table_cell_left), 
     Paragraph('Raspberry Pi', table_cell_left),
     Paragraph('USB-C (5V 3A)', table_cell_left)],
    [Paragraph('Network', table_cell_left), 
     Paragraph('Raspberry Pi', table_cell_left), 
     Paragraph('Router/Switch', table_cell_left),
     Paragraph('Ethernet/WiFi', table_cell_left)],
]

conn_table = Table(conn_data, colWidths=[3*cm, 3.5*cm, 3.5*cm, 4*cm])
conn_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E79')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('BACKGROUND', (0, 1), (-1, 1), colors.white),
    ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 3), (-1, 3), colors.white),
    ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#F5F5F5')),
    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ('RIGHTPADDING', (0, 0), (-1, -1), 8),
]))
story.append(Spacer(1, 12))
story.append(conn_table)
story.append(Paragraph('<i>Table 4: Physical connections</i>', caption_style))

story.append(PageBreak())

# ===============================================
# 4. SOFTWARE ARCHITECTURE
# ===============================================
story.append(Paragraph('<b>4. Software Architecture</b>', h1_style))
story.append(Spacer(1, 12))

story.append(Paragraph('<b>4.1 Component Overview</b>', h2_style))
story.append(Paragraph(
    'The software is organized into three main components: the core detection engine, the web server with '
    'REST API, and the browser-based dashboard. The detection engine handles all SDR communication and '
    'signal processing. The web server provides a clean API for accessing detection data and controlling '
    'the system. The dashboard offers real-time visualization of detected signals.',
    body_style
))

arch_text = '''
┌─────────────────────────────────────────────────────────────────────┐
│                    SOFTWARE COMPONENTS                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  drone_detector.py          web_server.py                          │
│  ┌────────────────────┐     ┌────────────────────────────────┐     │
│  │ DroneDetector      │     │ DetectorHTTPHandler            │     │
│  │ ├─ initialize_sdr()│     │ ├─ GET /api/status             │     │
│  │ ├─ scan_frequency()│────▶│ ├─ GET /api/detections         │     │
│  │ ├─ scan_cycle()    │     │ ├─ GET /api/frequencies        │     │
│  │ └─ start()/stop()  │     │ ├─ POST /api/start             │     │
│  │                    │     │ └─ POST /api/stop              │     │
│  │ SignalAnalyzer     │     │                                │     │
│  │ ├─ calculate_      │     │ DetectorAPI                    │     │
│  │ │  power_spectrum()│     │ ├─ get_status()                │     │
│  │ ├─ detect_peaks()  │     │ ├─ get_detections()            │     │
│  │ └─ analyze_signal_ │     │ └─ set_frequency_bands()       │     │
│  │    pattern()       │     │                                │     │
│  └────────────────────┘     └────────────────────────────────┘     │
│           │                            │                           │
│           │    ┌───────────────────────┘                           │
│           ▼    ▼                                                    │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                    DATA FLOW                                 │   │
│  │  SDR Samples → FFT → Peak Detection → Classification        │   │
│  │       ↓                                                      │   │
│  │  DroneDetection Object → JSON → WebSocket/HTTP Response     │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
'''

story.append(Spacer(1, 12))
story.append(Preformatted(arch_text, code_style))

story.append(Paragraph('<b>4.2 Frequency Bands Configuration</b>', h2_style))

freq_data = [
    [Paragraph('<b>Band Key</b>', table_header_style), 
     Paragraph('<b>Center Freq</b>', table_header_style), 
     Paragraph('<b>Bandwidth</b>', table_header_style),
     Paragraph('<b>Drone Types</b>', table_header_style)],
    [Paragraph('433_control', table_cell_left), 
     Paragraph('433.92 MHz', table_cell_left), 
     Paragraph('2 MHz', table_cell_style),
     Paragraph('Hubsan, Syma, Generic RC', table_cell_left)],
    [Paragraph('868_control', table_cell_left), 
     Paragraph('868.0 MHz', table_cell_left), 
     Paragraph('2 MHz', table_cell_style),
     Paragraph('DJI (EU), Parrot', table_cell_left)],
    [Paragraph('915_control', table_cell_left), 
     Paragraph('915.0 MHz', table_cell_left), 
     Paragraph('2 MHz', table_cell_style),
     Paragraph('DJI (US), Autel, Skydio', table_cell_left)],
    [Paragraph('24_data', table_cell_left), 
     Paragraph('2440 MHz', table_cell_left), 
     Paragraph('20 MHz', table_cell_style),
     Paragraph('DJI Mavic, Phantom, Mini', table_cell_left)],
    [Paragraph('58_video', table_cell_left), 
     Paragraph('5800 MHz', table_cell_left), 
     Paragraph('10 MHz', table_cell_style),
     Paragraph('FPV Racing, DJI FPV', table_cell_left)],
]

freq_table = Table(freq_data, colWidths=[3*cm, 3*cm, 2.5*cm, 5.5*cm])
freq_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E79')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('BACKGROUND', (0, 1), (-1, 1), colors.white),
    ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 3), (-1, 3), colors.white),
    ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 5), (-1, 5), colors.white),
    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('LEFTPADDING', (0, 0), (-1, -1), 6),
    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
]))
story.append(Spacer(1, 12))
story.append(freq_table)
story.append(Paragraph('<i>Table 5: Monitored frequency bands</i>', caption_style))

story.append(PageBreak())

# ===============================================
# 5. INSTALLATION GUIDE
# ===============================================
story.append(Paragraph('<b>5. Installation Guide</b>', h1_style))
story.append(Spacer(1, 12))

story.append(Paragraph('<b>5.1 Prerequisites</b>', h2_style))
story.append(Paragraph(
    'Before beginning the installation, ensure you have a Raspberry Pi 4 with Raspberry Pi OS (64-bit) '
    'installed and updated. The RTL-SDR device should be connected to a USB 3.0 port for optimal performance. '
    'A stable network connection is required for accessing the web interface.',
    body_style
))

story.append(Paragraph('<b>5.2 Quick Installation</b>', h2_style))
story.append(Paragraph(
    'Execute the provided installation script which handles all dependencies, driver installation, '
    'and service configuration automatically. The script installs RTL-SDR drivers, Python dependencies, '
    'configures supervisor for auto-start, and sets up Nginx as a reverse proxy.',
    body_style
))

install_code = '''# Clone or copy project files
cd /opt
sudo mkdir -p drone-detector/app
sudo cp drone_detector.py web_server.py /opt/drone-detector/app/

# Run installation script
sudo chmod +x install.sh
sudo ./install.sh

# Verify installation
rtl_test -t
python3 -c "import rtlsdr; print('OK')"'''

story.append(Spacer(1, 8))
story.append(Preformatted(install_code, code_style))

story.append(Paragraph('<b>5.3 Manual Installation Steps</b>', h2_style))
story.append(Paragraph(
    'If you prefer manual installation or need to troubleshoot, follow these detailed steps:',
    body_style
))

manual_code = '''# Step 1: Install system dependencies
sudo apt-get update
sudo apt-get install -y git cmake build-essential libusb-1.0-0-dev \\
    python3-dev python3-pip python3-venv nginx supervisor

# Step 2: Build RTL-SDR from source
cd /opt/src
git clone https://github.com/osmocom/rtl-sdr.git
cd rtl-sdr && mkdir build && cd build
cmake ../ -DINSTALL_UDEV_RULES=ON
make && sudo make install && sudo ldconfig

# Step 3: Create Python virtual environment
python3 -m venv /opt/drone-detector/venv
source /opt/drone-detector/venv/bin/activate
pip install pyrtlsdr numpy scipy flask

# Step 4: Configure supervisor
sudo cp drone-detector.conf /etc/supervisor/conf.d/
sudo supervisorctl reread && sudo supervisorctl update

# Step 5: Start services
sudo supervisorctl start drone-detector
sudo supervisorctl start drone-detector-web'''

story.append(Spacer(1, 8))
story.append(Preformatted(manual_code, code_style))

story.append(PageBreak())

# ===============================================
# 6. CONFIGURATION
# ===============================================
story.append(Paragraph('<b>6. Configuration</b>', h1_style))
story.append(Spacer(1, 12))

story.append(Paragraph('<b>6.1 Main Configuration File</b>', h2_style))
story.append(Paragraph(
    'The system configuration is stored in config.json. This file controls scanning parameters, '
    'frequency bands, alert settings, and logging options. Modify these values according to your '
    'specific requirements and hardware capabilities.',
    body_style
))

config_code = '''{
    "detector": {
        "scan_interval": 0.5,
        "gain": "auto",
        "sample_rate": 2048000
    },
    "frequencies": {
        "enabled": ["433_control", "868_control", "24_data"]
    },
    "web_interface": {
        "port": 8080,
        "host": "0.0.0.0"
    },
    "detection_thresholds": {
        "433_control": 15,
        "24_data": 12
    }
}'''

story.append(Spacer(1, 8))
story.append(Preformatted(config_code, code_style))

story.append(Paragraph('<b>6.2 Configuration Parameters</b>', h2_style))

param_data = [
    [Paragraph('<b>Parameter</b>', table_header_style), 
     Paragraph('<b>Type</b>', table_header_style), 
     Paragraph('<b>Default</b>', table_header_style),
     Paragraph('<b>Description</b>', table_header_style)],
    [Paragraph('scan_interval', table_cell_left), 
     Paragraph('float', table_cell_style), 
     Paragraph('0.5', table_cell_style),
     Paragraph('Seconds between scan cycles', table_cell_left)],
    [Paragraph('gain', table_cell_left), 
     Paragraph('string/float', table_cell_style), 
     Paragraph('"auto"', table_cell_style),
     Paragraph('SDR gain setting', table_cell_left)],
    [Paragraph('sample_rate', table_cell_left), 
     Paragraph('int', table_cell_style), 
     Paragraph('2048000', table_cell_style),
     Paragraph('Samples per second', table_cell_left)],
    [Paragraph('port', table_cell_left), 
     Paragraph('int', table_cell_style), 
     Paragraph('8080', table_cell_style),
     Paragraph('Web server port', table_cell_left)],
]

param_table = Table(param_data, colWidths=[3*cm, 2.5*cm, 2.5*cm, 6*cm])
param_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E79')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('BACKGROUND', (0, 1), (-1, 1), colors.white),
    ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 3), (-1, 3), colors.white),
    ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#F5F5F5')),
    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('LEFTPADDING', (0, 0), (-1, -1), 6),
    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
]))
story.append(Spacer(1, 12))
story.append(param_table)
story.append(Paragraph('<i>Table 6: Configuration parameters</i>', caption_style))

story.append(PageBreak())

# ===============================================
# 7. API REFERENCE
# ===============================================
story.append(Paragraph('<b>7. API Reference</b>', h1_style))
story.append(Spacer(1, 12))

story.append(Paragraph('<b>7.1 REST Endpoints</b>', h2_style))
story.append(Paragraph(
    'The system provides a comprehensive REST API for programmatic access. All endpoints return JSON '
    'responses and support CORS for cross-origin requests. The API can be used to integrate the drone '
    'detector with other security systems, automation platforms, or custom applications.',
    body_style
))

api_data = [
    [Paragraph('<b>Method</b>', table_header_style), 
     Paragraph('<b>Endpoint</b>', table_header_style), 
     Paragraph('<b>Description</b>', table_header_style)],
    [Paragraph('GET', table_cell_style), 
     Paragraph('/api/status', table_cell_left), 
     Paragraph('System status and statistics', table_cell_left)],
    [Paragraph('GET', table_cell_style), 
     Paragraph('/api/detections', table_cell_left), 
     Paragraph('List recent detections', table_cell_left)],
    [Paragraph('GET', table_cell_style), 
     Paragraph('/api/frequencies', table_cell_left), 
     Paragraph('Available frequency bands', table_cell_left)],
    [Paragraph('GET', table_cell_style), 
     Paragraph('/api/stats', table_cell_left), 
     Paragraph('Detection statistics', table_cell_left)],
    [Paragraph('POST', table_cell_style), 
     Paragraph('/api/start', table_cell_left), 
     Paragraph('Start detection', table_cell_left)],
    [Paragraph('POST', table_cell_style), 
     Paragraph('/api/stop', table_cell_left), 
     Paragraph('Stop detection', table_cell_left)],
    [Paragraph('POST', table_cell_style), 
     Paragraph('/api/export', table_cell_left), 
     Paragraph('Export detection data', table_cell_left)],
]

api_table = Table(api_data, colWidths=[2*cm, 4*cm, 8*cm])
api_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E79')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('BACKGROUND', (0, 1), (-1, 1), colors.white),
    ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 3), (-1, 3), colors.white),
    ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 5), (-1, 5), colors.white),
    ('BACKGROUND', (0, 6), (-1, 6), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 7), (-1, 7), colors.white),
    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ('RIGHTPADDING', (0, 0), (-1, -1), 8),
]))
story.append(Spacer(1, 12))
story.append(api_table)
story.append(Paragraph('<i>Table 7: REST API endpoints</i>', caption_style))

story.append(Paragraph('<b>7.2 Example API Usage</b>', h2_style))

api_code = '''# Get system status
curl http://raspberry-pi:8080/api/status

# Response:
{
    "running": true,
    "timestamp": "2024-01-15T14:30:00",
    "statistics": {
        "total_detections": 127,
        "total_scans": 15420
    }
}

# Get recent detections
curl http://raspberry-pi:8080/api/detections?limit=5

# Start/stop detection
curl -X POST http://raspberry-pi:8080/api/start
curl -X POST http://raspberry-pi:8080/api/stop'''

story.append(Spacer(1, 8))
story.append(Preformatted(api_code, code_style))

story.append(PageBreak())

# ===============================================
# 8. TROUBLESHOOTING
# ===============================================
story.append(Paragraph('<b>8. Troubleshooting</b>', h1_style))
story.append(Spacer(1, 12))

story.append(Paragraph('<b>8.1 Common Issues</b>', h2_style))

issues_data = [
    [Paragraph('<b>Issue</b>', table_header_style), 
     Paragraph('<b>Cause</b>', table_header_style), 
     Paragraph('<b>Solution</b>', table_header_style)],
    [Paragraph('SDR not detected', table_cell_left), 
     Paragraph('Driver not loaded', table_cell_left), 
     Paragraph('Run: sudo ldconfig && rtl_test -t', table_cell_left)],
    [Paragraph('No detections', table_cell_left), 
     Paragraph('Threshold too high', table_cell_left), 
     Paragraph('Lower threshold in config.json', table_cell_left)],
    [Paragraph('High CPU usage', table_cell_left), 
     Paragraph('Scan interval too low', table_cell_left), 
     Paragraph('Increase scan_interval to 1.0', table_cell_left)],
    [Paragraph('Web UI not loading', table_cell_left), 
     Paragraph('Server not running', table_cell_left), 
     Paragraph('Check: sudo supervisorctl status', table_cell_left)],
    [Paragraph('USB errors', table_cell_left), 
     Paragraph('Power supply weak', table_cell_left), 
     Paragraph('Use dedicated 3A power supply', table_cell_left)],
]

issues_table = Table(issues_data, colWidths=[3.5*cm, 4*cm, 6.5*cm])
issues_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E79')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('BACKGROUND', (0, 1), (-1, 1), colors.white),
    ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 3), (-1, 3), colors.white),
    ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#F5F5F5')),
    ('BACKGROUND', (0, 5), (-1, 5), colors.white),
    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('LEFTPADDING', (0, 0), (-1, -1), 6),
    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
]))
story.append(Spacer(1, 12))
story.append(issues_table)
story.append(Paragraph('<i>Table 8: Troubleshooting guide</i>', caption_style))

story.append(Paragraph('<b>8.2 Diagnostic Commands</b>', h2_style))

diag_code = '''# Test SDR device
rtl_test -t

# Check USB devices
lsusb | grep RTL

# Monitor system logs
tail -f /var/log/drone-detector/detector.log

# Check service status
sudo supervisorctl status drone-detector

# Test spectrum scan manually
rtl_power -f 433M:434M:1k -e 10s spectrum.csv

# Monitor CPU/memory
htop'''

story.append(Spacer(1, 8))
story.append(Preformatted(diag_code, code_style))

story.append(Paragraph('<b>8.3 Performance Optimization</b>', h2_style))
story.append(Paragraph(
    'For optimal performance, consider the following recommendations. Use a dedicated USB 3.0 port for the '
    'SDR device to ensure sufficient bandwidth. Disable unnecessary services on the Raspberry Pi to free up '
    'CPU resources. Consider using a heatsink or active cooling to prevent thermal throttling during extended '
    'operation. For 24/7 monitoring, a wired Ethernet connection is more reliable than WiFi.',
    body_style
))

# Сборка документа
doc.build(story)

# Добавление метаданных Z.ai
import subprocess
subprocess.run(['python', 'scripts/add_zai_metadata.py', 
                '/home/z/my-project/download/drone-detector/docs/drone_detector_guide.pdf'],
               cwd='/home/z/my-project')

print("Documentation generated successfully!")
