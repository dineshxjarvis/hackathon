"""
Compliance Utility for AgriFlow.
Generates structured, RBI-DLG compliant Key Fact Statement (KFS) PDFs using ReportLab.
"""
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, Any

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

logger = logging.getLogger(__name__)

# Base output directory for generated KFS PDFs
KFS_OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "kfs"))

def generate_kfs_pdf(loan_data: Dict[str, Any]) -> str:
    """
    Generate an RBI-compliant Key Fact Statement (KFS) PDF.
    
    Args:
        loan_data: Dictionary containing:
            - name: str (Borrower's name)
            - mobile: str (Borrower's mobile)
            - amount: float (Loan amount in INR)
            - loan_id: int/str (Optional loan transaction reference)
            
    Returns:
        Absolute filepath to the generated PDF.
    """
    # Enforce directory existence
    os.makedirs(KFS_OUTPUT_DIR, exist_ok=True)
    
    name = loan_data.get("name", "Farmer Profile")
    mobile = loan_data.get("mobile", "9999999999")
    amount = float(loan_data.get("amount", 10000.0))
    loan_id = loan_data.get("loan_id", f"TXN_{mobile[-4:]}_{int(datetime.now().timestamp())}")
    
    # Financial metrics
    apr = 8.0  # 8% p.a.
    processing_fee_rate = 1.0  # 1% of loan amount
    processing_fee = amount * (processing_fee_rate / 100.0)
    tenure_months = 12
    emi = amount * (1 + (apr / 100.0)) / tenure_months
    late_penalty = "18% p.a. on overdue amount"
    
    # Cooling-off period (24 hours statutory statutory requirement under RBI DLG)
    now = datetime.now()
    cooling_off_expires_at = now + timedelta(hours=24)
    
    # Output file path
    filename = f"KFS_{mobile}_{int(now.timestamp())}.pdf"
    filepath = os.path.join(KFS_OUTPUT_DIR, filename)
    
    # Build Document
    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    
    # Define custom clean styling
    title_style = ParagraphStyle(
        'KFSTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        textColor=colors.HexColor('#1A365D'),
        spaceAfter=15,
        alignment=1  # Centered
    )
    
    subtitle_style = ParagraphStyle(
        'KFSSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=10,
        textColor=colors.HexColor('#4A5568'),
        spaceAfter=25,
        alignment=1
    )
    
    section_heading = ParagraphStyle(
        'KFSSection',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        textColor=colors.HexColor('#2C5282'),
        spaceBefore=15,
        spaceAfter=10
    )
    
    body_style = ParagraphStyle(
        'KFSBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#2D3748'),
        leading=14
    )
    
    table_cell_style = ParagraphStyle(
        'KFSCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        textColor=colors.HexColor('#2D3748'),
        leading=12
    )
    
    table_header_style = ParagraphStyle(
        'KFSHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=colors.HexColor('#FFFFFF'),
        leading=12
    )

    story = []
    
    # Header Branding
    story.append(Paragraph("AgriFlow Digital Lending Platform", title_style))
    story.append(Paragraph("KEY FACT STATEMENT (KFS) & SANCTION LETTER<br/>(Issued in compliance with RBI Digital Lending Guidelines)", subtitle_style))
    
    story.append(Spacer(1, 10))
    
    # Basic Sanction Info Table
    info_data = [
        [
            Paragraph("<b>Sanction Letter ID:</b>", body_style), 
            Paragraph(str(loan_id), body_style),
            Paragraph("<b>Date of Issue:</b>", body_style), 
            Paragraph(now.strftime("%Y-%m-%d %H:%M:%S"), body_style)
        ],
        [
            Paragraph("<b>Borrower Name:</b>", body_style), 
            Paragraph(name, body_style),
            Paragraph("<b>Registered Mobile:</b>", body_style), 
            Paragraph(mobile, body_style)
        ]
    ]
    info_table = Table(info_data, colWidths=[120, 150, 100, 160])
    info_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
    ]))
    story.append(info_table)
    
    story.append(Spacer(1, 20))
    
    # Core Loan Parameters Table
    story.append(Paragraph("1. Key Loan Terms and Conditions", section_heading))
    
    kfs_data = [
        [Paragraph("Parameter", table_header_style), Paragraph("Details / Value", table_header_style)],
        [Paragraph("<b>Loan Disbursed Amount</b>", table_cell_style), Paragraph(f"₹{amount:,.2f}", table_cell_style)],
        [Paragraph("<b>Annual Percentage Rate (APR)</b>", table_cell_style), Paragraph(f"{apr:.2f}% per annum (reducing balance)", table_cell_style)],
        [Paragraph("<b>Tenure</b>", table_cell_style), Paragraph(f"{tenure_months} Months", table_cell_style)],
        [Paragraph("<b>Repayment Frequency</b>", table_cell_style), Paragraph("Monthly Auto-Debit / Mandi Settlement Deductions", table_cell_style)],
        [Paragraph("<b>Equated Monthly Installment (EMI)</b>", table_cell_style), Paragraph(f"₹{emi:,.2f}", table_cell_style)],
        [Paragraph("<b>One-time Processing Fee (1% inclusive of GST)</b>", table_cell_style), Paragraph(f"₹{processing_fee:,.2f}", table_cell_style)],
        [Paragraph("<b>Net Disbursed to Bank Account</b>", table_cell_style), Paragraph(f"₹{amount - processing_fee:,.2f}", table_cell_style)],
        [Paragraph("<b>Late Payment Penal Interest Rate</b>", table_cell_style), Paragraph(late_penalty, table_cell_style)],
    ]
    
    kfs_table = Table(kfs_data, colWidths=[240, 290])
    kfs_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C5282')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E0')),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F7FAFC')]),
    ]))
    story.append(kfs_table)
    
    story.append(Spacer(1, 20))
    
    # Regulatory Mandates: Cooling-off Period & Cancellation
    story.append(Paragraph("2. Statutory Cooling-Off Period & Right to Cancel", section_heading))
    cooling_off_text = (
        f"As per the Reserve Bank of India (RBI) Digital Lending Guidelines, the borrower is entitled to "
        f"a statutory <b>cooling-off / look-up period of 24 hours</b> to review the loan conditions. During this period, "
        f"you may cancel the loan contract without any penalty. If cancelled, only the proportionate APR "
        f"and one-time processing fee would be payable. <br/><br/>"
        f"⏰ <b>Your Cooling-Off Period Expires On:</b> <font color='#C53030'><b>{cooling_off_expires_at.strftime('%Y-%m-%d %H:%M:%S')}</b></font>"
    )
    story.append(Paragraph(cooling_off_text, body_style))
    
    story.append(Spacer(1, 20))
    
    # Grievance Redressal
    story.append(Paragraph("3. Grievance Redressal & Support", section_heading))
    support_text = (
        "For any queries, complaints, or feedback regarding your credit, please reach out to our "
        "Grievance Redressal Officer (GRO) at <b>support@agriflow.in</b> or call our helpline at <b>+91 44 2830 0021</b>. "
        "We are committed to resolving all escalations within 15 working days."
    )
    story.append(Paragraph(support_text, body_style))
    
    story.append(Spacer(1, 30))
    
    # Signatures
    sig_data = [
        [Paragraph("_____________________________<br/>Authorized Signatory<br/><b>AgriFlow Digital</b>", body_style),
         Paragraph("_____________________________<br/>Borrower Acceptance Signature<br/><b>(Electronically Signed via OTP)</b>", body_style)]
    ]
    sig_table = Table(sig_data, colWidths=[270, 270])
    sig_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(sig_table)
    
    # Build the document
    doc.build(story)
    logger.info(f"✓ Key Fact Statement generated successfully: {filepath}")
    
    return filepath
