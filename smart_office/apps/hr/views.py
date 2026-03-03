"""
Views for HR and Leave Management.
Handles leave requests, leave balance, and employee management.
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Q
from datetime import datetime, timedelta

from .models import Employee, LeaveType, LeaveRequest, LeaveBalance
from .serializers import (
    EmployeeSerializer, LeaveTypeSerializer, LeaveBalanceSerializer,
    LeaveRequestSerializer, LeaveRequestCreateUpdateSerializer,
    LeaveRequestApprovalSerializer
)
from .tasks import send_leave_notification, generate_leave_confirmation_pdf


def get_response_envelope(status_code, data=None, message=''):
    """Standard response envelope."""
    return {
        'status': 'success' if 200 <= status_code < 300 else 'error',
        'data': data,
        'message': message,
    }


class EmployeeViewSet(viewsets.ModelViewSet):
    """ViewSet for Employee management."""
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active', 'user__department']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'user__employee_id']
    ordering_fields = ['user__first_name', 'hire_date']

    def get_queryset(self):
        """Filter employees based on user role."""
        user = self.request.user
        if user.is_staff:
            return Employee.objects.all()
        return Employee.objects.filter(user=user)


class LeaveTypeViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for LeaveType (admin only for write operations)."""
    queryset = LeaveType.objects.filter(is_active=True)
    serializer_class = LeaveTypeSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['requires_approval']


class LeaveBalanceViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing leave balances."""
    serializer_class = LeaveBalanceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['year', 'leave_type']
    ordering_fields = ['year', 'leave_type']

    def get_queryset(self):
        """Get leave balances for current user's employee record."""
        user = self.request.user
        if user.is_staff:
            return LeaveBalance.objects.all()
        
        try:
            employee = Employee.objects.get(user=user)
            return LeaveBalance.objects.filter(employee=employee)
        except Employee.DoesNotExist:
            return LeaveBalance.objects.none()

    @action(detail=False, methods=['get'])
    def current_year(self, request):
        """Get current year leave balance."""
        current_year = timezone.now().year
        queryset = self.get_queryset().filter(year=current_year)
        serializer = self.get_serializer(queryset, many=True)
        
        return Response(
            get_response_envelope(status.HTTP_200_OK, serializer.data)
        )


class LeaveRequestViewSet(viewsets.ModelViewSet):
    """ViewSet for managing leave requests."""
    serializer_class = LeaveRequestSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'leave_type', 'employee']
    ordering_fields = ['-created_at', 'start_date']

    def get_queryset(self):
        """Get leave requests based on user role."""
        user = self.request.user
        
        if user.is_staff:
            return LeaveRequest.objects.all()
        
        try:
            employee = Employee.objects.get(user=user)
            # Show employee's own requests and requests they need to approve
            return LeaveRequest.objects.filter(
                Q(employee=employee) | Q(employee__manager__user=user)
            )
        except Employee.DoesNotExist:
            return LeaveRequest.objects.none()

    def get_serializer_class(self):
        """Use different serializer for create/update."""
        if self.action in ['create', 'update', 'partial_update']:
            return LeaveRequestCreateUpdateSerializer
        return LeaveRequestSerializer

    def create(self, request, *args, **kwargs):
        """Submit a leave request."""
        try:
            employee = Employee.objects.get(user=request.user)
        except Employee.DoesNotExist:
            return Response(
                get_response_envelope(
                    status.HTTP_400_BAD_REQUEST,
                    None,
                    'Employee record not found for user.'
                ),
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Check leave balance
        leave_type = serializer.validated_data['leave_type']
        start_date = serializer.validated_data['start_date']
        end_date = serializer.validated_data['end_date']
        
        duration_days = (end_date - start_date).days + 1
        
        try:
            balance = LeaveBalance.objects.get(
                employee=employee,
                leave_type=leave_type,
                year=start_date.year
            )
            
            if not balance.can_submit_leave(duration_days):
                return Response(
                    get_response_envelope(
                        status.HTTP_400_BAD_REQUEST,
                        {
                            'available_days': balance.remaining_days,
                            'requested_days': duration_days
                        },
                        f'Insufficient leave balance. Available: {balance.remaining_days} days.'
                    ),
                    status=status.HTTP_400_BAD_REQUEST
                )
        except LeaveBalance.DoesNotExist:
            return Response(
                get_response_envelope(
                    status.HTTP_400_BAD_REQUEST,
                    None,
                    'Leave balance not found for this leave type and year.'
                ),
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create leave request
        leave_request = serializer.save(employee=employee)
        
        # Send notification
        send_leave_notification.delay(leave_request.id, 'SUBMITTED')
        
        response_serializer = LeaveRequestSerializer(leave_request)
        return Response(
            get_response_envelope(
                status.HTTP_201_CREATED,
                response_serializer.data,
                'Leave request submitted successfully.'
            ),
            status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a leave request."""
        leave_request = self.get_object()
        
        # Check if user is manager
        if not (request.user.is_staff or leave_request.employee.manager.user == request.user):
            return Response(
                get_response_envelope(
                    status.HTTP_403_FORBIDDEN,
                    None,
                    'Only manager or admin can approve leave requests.'
                ),
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = LeaveRequestApprovalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        leave_request.approve(
            approver=request.user,
            comment=serializer.validated_data.get('approval_comment', '')
        )
        
        # Send notification and generate PDF
        send_leave_notification.delay(leave_request.id, 'APPROVED')
        generate_leave_confirmation_pdf.delay(leave_request.id)
        
        response_serializer = LeaveRequestSerializer(leave_request)
        return Response(
            get_response_envelope(
                status.HTTP_200_OK,
                response_serializer.data,
                'Leave request approved successfully.'
            )
        )

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject a leave request."""
        leave_request = self.get_object()
        
        # Check if user is manager
        if not (request.user.is_staff or leave_request.employee.manager.user == request.user):
            return Response(
                get_response_envelope(
                    status.HTTP_403_FORBIDDEN,
                    None,
                    'Only manager or admin can reject leave requests.'
                ),
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = LeaveRequestApprovalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        leave_request.reject(
            approver=request.user,
            comment=serializer.validated_data.get('approval_comment', '')
        )
        
        # Send notification
        send_leave_notification.delay(leave_request.id, 'REJECTED')
        
        response_serializer = LeaveRequestSerializer(leave_request)
        return Response(
            get_response_envelope(
                status.HTTP_200_OK,
                response_serializer.data,
                'Leave request rejected.'
            )
        )

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a leave request."""
        leave_request = self.get_object()
        
        # Only employee or admin can cancel
        if not (request.user == leave_request.employee.user or request.user.is_staff):
            return Response(
                get_response_envelope(
                    status.HTTP_403_FORBIDDEN,
                    None,
                    'You can only cancel your own leave requests.'
                ),
                status=status.HTTP_403_FORBIDDEN
            )

        if leave_request.status == 'APPROVED':
            return Response(
                get_response_envelope(
                    status.HTTP_400_BAD_REQUEST,
                    None,
                    'Cannot cancel approved leave. Contact HR.'
                ),
                status=status.HTTP_400_BAD_REQUEST
            )

        leave_request.cancel()
        response_serializer = LeaveRequestSerializer(leave_request)
        return Response(
            get_response_envelope(
                status.HTTP_200_OK,
                response_serializer.data,
                'Leave request cancelled.'
            )
        )

    @action(detail=False, methods=['get'])
    def my_requests(self, request):
        """Get current user's leave requests."""
        try:
            employee = Employee.objects.get(user=request.user)
            queryset = LeaveRequest.objects.filter(employee=employee).order_by('-created_at')
            
            # Filter by status if provided
            status_filter = request.query_params.get('status')
            if status_filter:
                queryset = queryset.filter(status=status_filter)
            
            serializer = LeaveRequestSerializer(queryset, many=True)
            return Response(
                get_response_envelope(status.HTTP_200_OK, serializer.data)
            )
        except Employee.DoesNotExist:
            return Response(
                get_response_envelope(
                    status.HTTP_400_BAD_REQUEST,
                    None,
                    'Employee record not found.'
                ),
                status=status.HTTP_400_BAD_REQUEST
            )
