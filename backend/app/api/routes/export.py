"""
Export API routes for SAR reports
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy.orm import Session
import io
import json
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch

from ...core.database import get_db
from ...services.sar_service import SARService

router = APIRouter(prefix="/export", tags=["export"])


@router.get("/sar/{sar_id}/json")
def export_sar_json(
    sar_id: int,
    db: Session = Depends(get_db)
):
    """
    Export SAR narrative as JSON
    """
    sar = SARService.get_sar(db, sar_id)
    
    if not sar:
        raise HTTPException(status_code=404, detail="SAR narrative not found")
    
    export_data = {
        "id": sar.id,
        "account_id": sar.account_id,
        "customer_name": sar.customer_name,
        "summary": sar.summary,
        "customer_behavior": sar.customer_behavior,
        "suspicious_pattern": sar.suspicious_pattern,
        "risk_explanation": sar.risk_explanation,
        "transaction_timeline": sar.transaction_timeline,
        "full_narrative": sar.full_narrative,
        "status": sar.status,
        "created_at": sar.created_at.isoformat() if sar.created_at else None,
        "updated_at": sar.updated_at.isoformat() if sar.updated_at else None
    }
    
    return JSONResponse(
        content=export_data,
        headers={
            "Content-Disposition": f"attachment; filename=SAR_{sar_id}.json"
        }
    )


@router.get("/sar/{sar_id}/pdf")
def export_sar_pdf(
    sar_id: int,
    db: Session = Depends(get_db)
):
    """
    Export SAR narrative as PDF
    """
    sar = SARService.get_sar(db, sar_id)
    
    if not sar:
        raise HTTPException(status_code=404, detail="SAR narrative not found")
    
    # Create PDF in memory
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor='#1a1a1a',
        spaceAfter=12,
        alignment=1  # Center alignment
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor='#333333',
        spaceAfter=6,
        spaceBefore=12
    )
    
    body_style = styles['BodyText']
    
    # Build PDF content
    story.append(Paragraph("SUSPICIOUS ACTIVITY REPORT (SAR)", title_style))
    story.append(Spacer(1, 0.2 * inch))
    
    # Account Information
    story.append(Paragraph(f"<b>Account ID:</b> {sar.account_id}", body_style))
    story.append(Paragraph(f"<b>Customer Name:</b> {sar.customer_name}", body_style))
    story.append(Paragraph(f"<b>Status:</b> {sar.status.upper()}", body_style))
    story.append(Spacer(1, 0.3 * inch))
    
    # Summary Section
    story.append(Paragraph("EXECUTIVE SUMMARY", heading_style))
    story.append(Paragraph(sar.summary.replace('\n', '<br/>'), body_style))
    story.append(Spacer(1, 0.2 * inch))
    
    # Customer Behavior
    story.append(Paragraph("CUSTOMER BEHAVIOR ANALYSIS", heading_style))
    story.append(Paragraph(sar.customer_behavior.replace('\n', '<br/>'), body_style))
    story.append(Spacer(1, 0.2 * inch))
    
    # Suspicious Pattern
    story.append(Paragraph("SUSPICIOUS PATTERNS IDENTIFIED", heading_style))
    story.append(Paragraph(sar.suspicious_pattern.replace('\n', '<br/>'), body_style))
    story.append(Spacer(1, 0.2 * inch))
    
    # Risk Explanation
    story.append(Paragraph("RISK ASSESSMENT", heading_style))
    story.append(Paragraph(sar.risk_explanation.replace('\n', '<br/>'), body_style))
    story.append(Spacer(1, 0.2 * inch))
    
    # Transaction Timeline
    story.append(Paragraph("TRANSACTION TIMELINE", heading_style))
    timeline_text = sar.transaction_timeline.replace('\n', '<br/>')
    story.append(Paragraph(timeline_text, body_style))
    
    # Build PDF
    doc.build(story)
    
    # Return PDF
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=SAR_{sar_id}.pdf"
        }
    )
