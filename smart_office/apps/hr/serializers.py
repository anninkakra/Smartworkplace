"""
Serializers for HR and Leave Management.
"""
from rest_framework import serializers
from .models import Employee, LeaveType, LeaveRequest, LeaveBalance


class EmployeeSerializer(serializers.ModelSerializer):
    """Serializer for Employee."""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    manager_name = serializers.CharField(source='manager.user.get_full_name', read_only=True)
    department = serializers.CharField(source='user.get_department_display', read_only=True)
    
    class Meta:
        model = Employee
        fields = [
            'id', 'user', 'user_name', 'manager', 'manager_name',
            'hire_date', 'is_active', 'department'
        ]
        read_only_fields = ['id']


class LeaveTypeSerializer(serializers.ModelSerializer):
    """Serializer for LeaveType."""
    
    class Meta:
        model = LeaveType
        fields = [
            'id', 'name', 'max_days_per_year', 'requires_approval',
            'carry_over', 'is_active'
        ]
        read_only_fields = ['id']


class LeaveBalanceSerializer(serializers.ModelSerializer):
    """Serializer for LeaveBalance."""
    leave_type_name = serializers.CharField(source='leave_type.name', read_only=True)
    remaining_days = serializers.SerializerMethodField()
    
    class Meta:
        model = LeaveBalance
        fields = [
            'id', 'leave_type', 'leave_type_name', 'year',
            'total_days', 'used_days', 'remaining_days'
        ]
        read_only_fields = ['id', 'remaining_days']

    def get_remaining_days(self, obj):
        """Return calculated remaining days."""
        return obj.remaining_days


class LeaveRequestSerializer(serializers.ModelSerializer):
    """Serializer for LeaveRequest."""
    employee_name = serializers.CharField(source='employee.user.get_full_name', read_only=True)
    leave_type_name = serializers.CharField(source='leave_type.name', read_only=True)
    approver_name = serializers.CharField(source='approver.get_full_name', read_only=True)
    duration_days = serializers.SerializerMethodField()
    
    class Meta:
        model = LeaveRequest
        fields = [
            'id', 'employee', 'employee_name', 'leave_type', 'leave_type_name',
            'start_date', 'end_date', 'duration_days', 'reason', 'status',
            'approver', 'approver_name', 'approval_comment', 'supporting_document',
            'created_at', 'updated_at', 'approved_at'
        ]
        read_only_fields = ['id', 'status', 'approver', 'approval_comment', 'approved_at', 'created_at', 'updated_at']

    def get_duration_days(self, obj):
        """Return calculated duration."""
        return obj.get_duration_days()


class LeaveRequestCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating leave requests."""
    
    class Meta:
        model = LeaveRequest
        fields = [
            'employee', 'leave_type', 'start_date', 'end_date',
            'reason', 'supporting_document'
        ]

    def validate(self, attrs):
        """Validate leave request."""
        from django.utils import timezone
        
        if attrs['start_date'] < timezone.now().date():
            raise serializers.ValidationError('Leave start date cannot be in the past.')
        
        if attrs['end_date'] < attrs['start_date']:
            raise serializers.ValidationError('Leave end date must be after start date.')
        
        return attrs


class LeaveRequestApprovalSerializer(serializers.ModelSerializer):
    """Serializer for approving/rejecting leave requests."""
    approval_comment = serializers.CharField(required=False, allow_blank=True)
    
    class Meta:
        model = LeaveRequest
        fields = ['approval_comment']


class LeaveReportSerializer(serializers.Serializer):
    """Serializer for leave reports."""
    employee_id = serializers.CharField()
    employee_name = serializers.CharField()
    leave_type = serializers.CharField()
    total_days = serializers.IntegerField()
    used_days = serializers.IntegerField()
    remaining_days = serializers.IntegerField()
    pending_requests = serializers.IntegerField()
    approved_requests = serializers.IntegerField()
