"""
HR and Leave Management models.
Employee, LeaveType, LeaveRequest, LeaveBalance models.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django_extensions.db.models import TimeStampedModel

User = get_user_model()


class Employee(models.Model):
    """
    Employee model linked to User.
    Stores employee-specific information.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employee')
    manager = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='subordinates'
    )
    hire_date = models.DateField(help_text='Employee hire/start date')
    is_active = models.BooleanField(default=True, help_text='Is employee currently active')
    
    class Meta:
        db_table = 'hr_employee'
        ordering = ['user__first_name', 'user__last_name']
        verbose_name = 'Employee'
        verbose_name_plural = 'Employees'

    def __str__(self):
        return f'{self.user.get_full_name()} ({self.user.employee_id})'


class LeaveType(models.Model):
    """
    Leave type configuration (annual leave, sick leave, etc.).
    Admin-only management.
    """
    name = models.CharField(
        max_length=50,
        unique=True,
        help_text='e.g., Annual Leave, Sick Leave, Casual Leave'
    )
    max_days_per_year = models.IntegerField(
        validators=[MinValueValidator(1)],
        help_text='Maximum days allowed per year'
    )
    requires_approval = models.BooleanField(
        default=True,
        help_text='Whether manager approval is required'
    )
    carry_over = models.BooleanField(
        default=False,
        help_text='Whether unused days carry over to next year'
    )
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'hr_leavetype'
        ordering = ['name']
        verbose_name = 'Leave Type'
        verbose_name_plural = 'Leave Types'

    def __str__(self):
        return self.name


class LeaveRequest(models.Model):
    """
    Leave request submission and tracking.
    Handles employee leave applications.
    """
    STATUS_CHOICES = [
        ('PENDING', 'Pending Approval'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('CANCELLED', 'Cancelled'),
    ]

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name='leave_requests'
    )
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.PROTECT,
        related_name='requests'
    )
    start_date = models.DateField(help_text='Leave start date')
    end_date = models.DateField(help_text='Leave end date (inclusive)')
    reason = models.TextField(help_text='Reason for leave')
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
        help_text='Current request status'
    )
    approver = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_leaves'
    )
    approval_comment = models.TextField(
        blank=True,
        help_text='Approval/rejection comment from manager'
    )
    
    # File attachment
    supporting_document = models.FileField(
        upload_to='leave_documents/',
        blank=True,
        null=True,
        help_text='Supporting document (e.g., medical certificate)'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'hr_leaverequest'
        ordering = ['-created_at']
        verbose_name = 'Leave Request'
        verbose_name_plural = 'Leave Requests'
        indexes = [
            models.Index(fields=['employee', 'status']),
            models.Index(fields=['status', 'created_at']),
        ]

    def __str__(self):
        return f'{self.employee.user.username} - {self.leave_type.name} ({self.start_date} to {self.end_date})'

    def get_duration_days(self):
        """Calculate number of leave days (excluding weekends if needed)."""
        from datetime import datetime, timedelta
        delta = self.end_date - self.start_date
        return delta.days + 1  # Include both start and end date

    def approve(self, approver, comment=''):
        """Approve leave request."""
        from django.utils import timezone
        
        self.status = 'APPROVED'
        self.approver = approver
        self.approval_comment = comment
        self.approved_at = timezone.now()
        self.save()
        
        # Update leave balance
        self._update_leave_balance()

    def reject(self, approver, comment=''):
        """Reject leave request."""
        self.status = 'REJECTED'
        self.approver = approver
        self.approval_comment = comment
        self.save()

    def cancel(self):
        """Cancel leave request."""
        self.status = 'CANCELLED'
        self.save()

    def _update_leave_balance(self):
        """Deduct approved leave from employee balance."""
        days = self.get_duration_days()
        balance = LeaveBalance.objects.get(
            employee=self.employee,
            leave_type=self.leave_type,
            year=self.start_date.year
        )
        balance.used_days += days
        balance.save()


class LeaveBalance(models.Model):
    """
    Leave balance tracking per employee, leave type, and year.
    Auto-generated at year start.
    """
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name='leave_balances'
    )
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.PROTECT,
        related_name='balances'
    )
    year = models.IntegerField(help_text='Calendar year')
    
    total_days = models.IntegerField(
        validators=[MinValueValidator(0)],
        help_text='Total days allocated for this year'
    )
    used_days = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text='Days used so far'
    )
    
    class Meta:
        db_table = 'hr_leavebalance'
        ordering = ['-year', 'leave_type']
        unique_together = ('employee', 'leave_type', 'year')
        verbose_name = 'Leave Balance'
        verbose_name_plural = 'Leave Balances'

    def __str__(self):
        return f'{self.employee.user.username} - {self.leave_type.name} ({self.year})'

    @property
    def remaining_days(self):
        """Calculate remaining leave days."""
        return max(0, self.total_days - self.used_days)

    def can_submit_leave(self, duration_days):
        """Check if employee can submit leave for given days."""
        return self.remaining_days >= duration_days
