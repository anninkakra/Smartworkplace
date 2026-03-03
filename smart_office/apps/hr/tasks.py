"""
Celery tasks for HR module.
Background jobs for email notifications and PDF generation.
"""
from celery import shared_task
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, Paragraph, Spacer
from reportlab.lib.units import inch

from .models import LeaveRequest


@shared_task
def send_leave_notification(leave_request_id, notification_type):
    """
    Send email notification for leave request.
    Types: SUBMITTED, APPROVED, REJECTED
    """
    try:
        leave_request = LeaveRequest.objects.get(id=leave_request_id)
    except LeaveRequest.DoesNotExist:
        return False

    recipient_email = leave_request.employee.user.email
    manager_email = leave_request.employee.manager.user.email if leave_request.employee.manager else None
    
    template_name = f'hr/emails/leave_{notification_type.lower()}.html'
    context = {
        'employee': leave_request.employee.user.get_full_name(),
        'leave_type': leave_request.leave_type.name,
        'start_date': leave_request.start_date.strftime('%Y-%m-%d'),
        'end_date': leave_request.end_date.strftime('%Y-%m-%d'),
        'days': leave_request.get_duration_days(),
        'reason': leave_request.reason,
        'status': leave_request.status,
    }

    try:
        html_message = render_to_string(template_name, context)
    except Exception as e:
        # Fallback to plain text
        html_message = f"""
        <h2>Leave {notification_type}</h2>
        <p>Employee: {context['employee']}</p>
        <p>Leave Type: {context['leave_type']}</p>
        <p>From: {context['start_date']} To: {context['end_date']}</p>
        <p>Duration: {context['days']} days</p>
        <p>Status: {context['status']}</p>
        """

    if notification_type == 'SUBMITTED':
        recipients = [manager_email] if manager_email else []
        subject = f'Leave Request - {leave_request.employee.user.username}'
    elif notification_type == 'APPROVED':
        recipients = [recipient_email]
        subject = 'Your Leave Request Has Been Approved'
    else:  # REJECTED
        recipients = [recipient_email]
        subject = 'Your Leave Request Has Been Rejected'

    if recipients:
        try:
            send_mail(
                subject,
                '',
                settings.DEFAULT_FROM_EMAIL,
                recipients,
                html_message=html_message,
                fail_silently=False,
            )
            return True
        except Exception as e:
            print(f'Error sending email: {str(e)}')
            return False

    return True


@shared_task
def generate_leave_confirmation_pdf(leave_request_id):
    """
    Generate PDF confirmation letter for approved leave.
    """
    try:
        leave_request = LeaveRequest.objects.get(id=leave_request_id)
    except LeaveRequest.DoesNotExist:
        return False

    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor='#333333',
        spaceAfter=30,
    )
    
    story = []
    
    # Title
    story.append(Paragraph('Leave Confirmation', title_style))
    story.append(Spacer(1, 0.3 * inch))
    
    # Content
    content_data = [
        ['Employee:', leave_request.employee.user.get_full_name()],
        ['Employee ID:', leave_request.employee.user.employee_id],
        ['Leave Type:', leave_request.leave_type.name],
        ['Start Date:', leave_request.start_date.strftime('%d %B %Y')],
        ['End Date:', leave_request.end_date.strftime('%d %B %Y')],
        ['Duration:', f'{leave_request.get_duration_days()} days'],
        ['Reason:', leave_request.reason],
        ['Status:', leave_request.status],
        ['Approved By:', leave_request.approver.get_full_name() if leave_request.approver else 'N/A'],
    ]
    
    table = Table(content_data, colWidths=[2 * inch, 4 * inch])
    table.setStyle([
        ('BACKGROUND', (0, 0), (0, -1), '#f0f0f0'),
        ('TEXTCOLOR', (0, 0), (-1, -1), '#000000'),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, '#cccccc'),
    ])
    
    story.append(table)
    story.append(Spacer(1, 0.5 * inch))
    
    # Footer
    footer_text = f'Generated on {datetime.now().strftime("%d %B %Y at %H:%M")}'
    story.append(Paragraph(footer_text, styles['Normal']))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    
    # Save PDF (optional: store in file field or S3)
    print(f'PDF generated for leave request {leave_request_id}')
    
    return True


@shared_task
def initialize_annual_leave_balances():
    """
    Initialize leave balances for all employees at the start of year.
    Should be run via cron job on 1st January.
    """
    from .models import Employee, LeaveBalance, LeaveType
    from datetime import date
    
    current_year = date.today().year
    employees = Employee.objects.filter(is_active=True)
    
    for employee in employees:
        for leave_type in LeaveType.objects.filter(is_active=True):
            LeaveBalance.objects.get_or_create(
                employee=employee,
                leave_type=leave_type,
                year=current_year,
                defaults={'total_days': leave_type.max_days_per_year}
            )
    
    return f'Initialized leave balances for {employees.count()} employees'
