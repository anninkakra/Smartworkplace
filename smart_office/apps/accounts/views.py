"""
Views for user authentication and account management.
Includes registration, login, MFA setup, and profile management.
"""
from rest_framework import status, viewsets, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model, authenticate
from django_otp.plugins.otp_totp.models import TOTP
from django_otp.plugins.otp_static.models import StaticDevice, StaticToken
from django_otp.util import random_hex
import qrcode
from io import BytesIO
import base64

from .serializers import (
    UserSerializer, UserRegistrationSerializer, MFASetupSerializer,
    MFAVerifySerializer, ChangePasswordSerializer
)

User = get_user_model()


def get_response_envelope(status_code, data=None, message=''):
    """
    Wrap response in standard JSON envelope.
    Used across all endpoints for consistency.
    """
    return {
        'status': 'success' if 200 <= status_code < 300 else 'error',
        'data': data,
        'message': message,
    }


class UserRegistrationView(mixins.CreateModelMixin, viewsets.GenericViewSet):
    """User registration endpoint."""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        """Register a new user."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        refresh = RefreshToken.for_user(user)
        
        response_data = {
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'message': 'User registered successfully. Please enable MFA.',
        }
        
        return Response(
            get_response_envelope(status.HTTP_201_CREATED, response_data),
            status=status.HTTP_201_CREATED
        )


class UserLoginView(TokenObtainPairView):
    """User login endpoint with MFA check."""
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        """Authenticate user and return tokens."""
        response = super().post(request, *args, **kwargs)
        
        if response.status_code == status.HTTP_200_OK:
            # Fetch user to check MFA status
            username = request.data.get('username')
            user = User.objects.get(username=username)
            
            user_data = UserSerializer(user).data
            response.data = get_response_envelope(
                status.HTTP_200_OK,
                {
                    'user': user_data,
                    'tokens': {
                        'refresh': response.data['refresh'],
                        'access': response.data['access'],
                    },
                    'mfa_enabled': user.is_mfa_enabled,
                },
                'Login successful'
            )
        
        return response


class MFASetupView(viewsets.ViewSet):
    """MFA (TOTP) setup endpoint."""
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'])
    def setup(self, request):
        """Generate QR code and backup codes for MFA setup."""
        user = request.user
        
        # Create TOTP device
        totp_device, created = TOTP.objects.get_or_create(
            user=user,
            defaults={'name': 'default', 'confirmed': False}
        )
        
        if created or not totp_device.confirmed:
            # Generate backup codes
            backup_device, _ = StaticDevice.objects.get_or_create(
                user=user,
                defaults={'name': 'backup', 'confirmed': False}
            )
            backup_device.token_set.all().delete()
            
            backup_codes = []
            for _ in range(10):
                token = StaticToken.objects.create(device=backup_device, token=random_hex(8))
                backup_codes.append(token.token)
            
            # Generate QR code
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(totp_device.config_url)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()
            
            response_data = {
                'qr_code': f'data:image/png;base64,{qr_code_base64}',
                'secret': totp_device.key,
                'backup_codes': backup_codes,
            }
            
            return Response(
                get_response_envelope(
                    status.HTTP_200_OK,
                    response_data,
                    'MFA setup initialized. Scan QR code or enter secret manually.'
                )
            )
        
        return Response(
            get_response_envelope(
                status.HTTP_400_BAD_REQUEST,
                None,
                'MFA already configured for this user.'
            ),
            status=status.HTTP_400_BAD_REQUEST
        )

    @action(detail=False, methods=['post'])
    def verify(self, request):
        """Verify MFA token and confirm setup."""
        serializer = MFAVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        token = serializer.validated_data['token']
        
        # Verify TOTP token
        totp_device = TOTP.objects.get(user=user, name='default')
        if totp_device.verify_token(token):
            totp_device.confirmed = True
            totp_device.save()
            
            backup_device = StaticDevice.objects.get(user=user, name='backup')
            backup_device.confirmed = True
            backup_device.save()
            
            user.enable_mfa()
            
            return Response(
                get_response_envelope(
                    status.HTTP_200_OK,
                    {'mfa_enabled': True},
                    'MFA enabled successfully.'
                )
            )
        
        return Response(
            get_response_envelope(
                status.HTTP_400_BAD_REQUEST,
                None,
                'Invalid MFA token.'
            ),
            status=status.HTTP_400_BAD_REQUEST
        )


class UserProfileView(viewsets.ViewSet):
    """User profile endpoints."""
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user profile."""
        serializer = UserSerializer(request.user)
        return Response(
            get_response_envelope(status.HTTP_200_OK, serializer.data)
        )

    @action(detail=False, methods=['put', 'patch'])
    def me(self, request):
        """Update current user profile."""
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(
            get_response_envelope(
                status.HTTP_200_OK,
                serializer.data,
                'Profile updated successfully.'
            )
        )

    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """Change user password."""
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response(
                get_response_envelope(
                    status.HTTP_400_BAD_REQUEST,
                    None,
                    'Old password is incorrect.'
                ),
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        return Response(
            get_response_envelope(
                status.HTTP_200_OK,
                None,
                'Password changed successfully.'
            )
        )


class LogoutView(viewsets.ViewSet):
    """User logout endpoint."""
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'])
    def logout(self, request):
        """Logout user (invalidate tokens on frontend)."""
        return Response(
            get_response_envelope(
                status.HTTP_200_OK,
                None,
                'Logged out successfully. Please clear tokens on client side.'
            )
        )
