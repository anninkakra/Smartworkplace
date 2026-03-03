"""
Serializers for user authentication and account management.
"""
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django_otp.plugins.otp_totp.models import TOTP
from django_otp.plugins.otp_static.models import StaticDevice, StaticToken
from django_otp.util import random_hex

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user profile information."""
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'employee_id', 'department', 'job_title', 'phone_number',
            'is_mfa_enabled', 'is_verified', 'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'is_verified', 'created_at']


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True, required=True)
    email = serializers.EmailField(required=True)
    employee_id = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'employee_id', 'department',
            'job_title', 'phone_number'
        ]

    def validate(self, attrs):
        """Validate that passwords match."""
        if attrs['password'] != attrs.pop('password_confirm'):
            raise ValidationError({'password': 'Passwords do not match.'})
        return attrs

    def create(self, validated_data):
        """Create and return a new user."""
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            employee_id=validated_data['employee_id'],
            department=validated_data.get('department', 'OTHER'),
            job_title=validated_data.get('job_title', ''),
            phone_number=validated_data.get('phone_number', ''),
        )
        return user


class MFASetupSerializer(serializers.Serializer):
    """Serializer for MFA setup response."""
    qr_code = serializers.CharField()
    secret = serializers.CharField()
    backup_codes = serializers.ListField(child=serializers.CharField())

    class Meta:
        fields = ['qr_code', 'secret', 'backup_codes']


class MFAVerifySerializer(serializers.Serializer):
    """Serializer for MFA verification."""
    token = serializers.CharField(max_length=6, min_length=6)
    
    def validate_token(self, value):
        """Validate token format."""
        if not value.isdigit():
            raise ValidationError('Token must be 6 digits.')
        return value


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password change."""
    old_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(write_only=True, required=True)

    def validate(self, attrs):
        """Validate that new passwords match."""
        if attrs['new_password'] != attrs.get('new_password_confirm'):
            raise ValidationError({'new_password': 'Passwords do not match.'})
        return attrs
