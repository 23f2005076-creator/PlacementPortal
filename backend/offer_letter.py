"""
Offer Letter Generator for Companies
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from datetime import datetime
import io

def generate_offer_letter(student_name, student_id, company_name, position, package, joining_date, location):
    """Generate PDF offer letter"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#2196F3'),
        spaceAfter=30,
        alignment=1  # Center alignment
    )
    
    # Header
    story.append(Paragraph(f"<b>{company_name}</b>", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Date
    date_style = ParagraphStyle(
        'DateStyle',
        parent=styles['Normal'],
        alignment=2  # Right alignment
    )
    story.append(Paragraph(f"Date: {datetime.now().strftime('%B %d, %Y')}", date_style))
    story.append(Spacer(1, 0.3*inch))
    
    # Recipient
    story.append(Paragraph(f"<b>{student_name}</b>", styles['Normal']))
    story.append(Paragraph(f"Student ID: {student_id}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Subject
    story.append(Paragraph("<b>OFFER LETTER</b>", styles['Heading2']))
    story.append(Spacer(1, 0.2*inch))
    
    # Body
    body_text = f"""
    Dear {student_name},
    <br/><br/>
    We are pleased to offer you the position of <b>{position}</b> at {company_name}.
    <br/><br/>
    <b>Terms and Conditions:</b>
    <br/><br/>
    <b>1. Position:</b> {position}
    <br/>
    <b>2. Compensation:</b> {package} per annum
    <br/>
    <b>3. Location:</b> {location}
    <br/>
    <b>4. Joining Date:</b> {joining_date}
    <br/><br/>
    We look forward to welcoming you to our team. Please confirm your acceptance of this offer by signing and returning a copy of this letter.
    <br/><br/>
    Best regards,
    <br/>
    <b>{company_name}</b>
    """
    
    story.append(Paragraph(body_text, styles['Normal']))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer
