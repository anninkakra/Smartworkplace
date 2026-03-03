"""Admin configuration for HR app."""
from django.contrib import admin
from .models import Employee, LeaveType, LeaveRequest, LeaveBalance


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    """Admin for Employee model."""
    list_display = ['user', 'manager', 'hire_date', 'is_active']
    list_filter = ['is_active', 'hire_date']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']
    readonly_fields = ['user']


@admin.register(LeaveType)
class LeaveTypeAdmin(admin.ModelAdmin):
    """Admin for LeaveType model."""
    list_display = ['name', 'max_days_per_year', 'requires_approval', 'is_active']
    list_filter = ['is_active', 'requires_approval', 'carry_over']
    search_fields = ['name']


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    """Admin for LeaveRequest model."""
    list_display = [
        'employee', 'leave_type', 'start_date', 'end_date',
        'status', 'approver', 'created_at'
    ]
    list_filter = ['status', 'leave_type', 'created_at']
    search_fields = ['employee__user__username', 'employee__user__first_name']
    readonly_fields = ['created_at', 'updated_at', 'approved_at']
    fieldsets = (
        ('Request Details', {
            'fields': ('employee', 'leave_type', 'start_date', 'end_date', 'reason')
        }),
        ('Approval', {
            'fields': ('status', 'approver', 'approval_comment', 'approved_at')
        }),
        ('Document', {
            'fields': ('supporting_document',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(LeaveBalance)
class LeaveBalanceAdmin(admin.ModelAdmin):
    """Admin for LeaveBalance model."""
    list_display = ['employee', 'leave_type', 'year', 'total_days', 'used_days', 'remaining_days']
    list_filter = ['year', 'leave_type']
    search_fields = ['employee__user__username']
    readonly_fields = ['employee', 'leave_type', 'year']
