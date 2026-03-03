"""
Utilities for PDF generation and document processing.
"""
from io import BytesIO
from django.template.loader import render_to_string
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib.units import inch
from weasyprint import HTML
import io


def generate_pdf_reportlab(template_name, context):
    """
    Generate PDF using ReportLab.
    Simple, lightweight alternative to WeasyPrint.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title = context.get('title', 'Document')
    story.append(Paragraph(title, styles['Heading1']))
    story.append(Spacer(1, 0.5 * inch))
    
    # Content
    if 'content' in context:
        story.append(Paragraph(context['content'], styles['Normal']))
        story.append(Spacer(1, 0.3 * inch))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_pdf_weasyprint(template_name, context):
    """
    Generate PDF using WeasyPrint.
    Better for complex HTML templating.
    """
    try:
        html_string = render_to_string(template_name, context)
        html = HTML(string=html_string, base_url='/')
        
        buffer = io.BytesIO()
        html.write_pdf(target=buffer)
        buffer.seek(0)
        return buffer
    except Exception as e:
        print(f'Error generating PDF: {str(e)}')
        return None


def generate_pdf(template_name, context, use_weasyprint=True):
    """
    Generate PDF from template and context.
    
    Args:
        template_name: Template file name
        context: Context dict for template rendering
        use_weasyprint: Whether to use WeasyPrint (True) or ReportLab (False)
    
    Returns:
        BytesIO buffer with PDF content
    """
    if use_weasyprint:
        return generate_pdf_weasyprint(template_name, context)
    else:
        return generate_pdf_reportlab(template_name, context)
