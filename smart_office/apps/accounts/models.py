"""
Models for user authentication and account management.
Custom user model with MFA support.
"""
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _


class CustomUser(AbstractUser):
    """
    Custom user model extending Django's AbstractUser.
    Includes additional fields for corporate environments.
    """
    DEPARTMENT_CHOICES = [
        ('HR', 'Human Resources'),
        ('IT', 'Information Technology'),
        ('FINANCE', 'Finance'),
        ('OPERATIONS', 'Operations'),
        ('SALES', 'Sales'),
        ('MARKETING', 'Marketing'),
        ('SUPPORT', 'Customer Support'),
        ('OTHER', 'Other'),
    ]

    # Corporate fields
    department = models.CharField(
        max_length=50,
        choices=DEPARTMENT_CHOICES,
        default='OTHER',
        help_text='Employee department'
    )
    job_title = models.CharField(
        max_length=100,
        blank=True,
        help_text='Job title/position'
    )
    employee_id = models.CharField(
        max_length=20,
        unique=True,
        help_text='Unique employee identifier'
    )
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        help_text='Contact phone number'
    )
    
    # MFA verification status
    is_mfa_enabled = models.BooleanField(
        default=False,
        help_text='Whether MFA is enabled for this user'
    )
    is_verified = models.BooleanField(
        default=False,
        help_text='Whether user email is verified'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'auth_customuser'
        swappable = 'AUTH_USER_MODEL'
        ordering = ['-created_at']
        verbose_name = _('User')
        verbose_name_plural = _('Users')

    def __str__(self):
        return f'{self.get_full_name()} ({self.employee_id})'

    def enable_mfa(self):
        """Enable MFA for user."""
        self.is_mfa_enabled = True
        self.save()

    def disable_mfa(self):
        """Disable MFA for user."""
        self.is_mfa_enabled = False
        self.save()

    def get_full_info(self):
        """Return formatted user information."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.get_full_name(),
            'employee_id': self.employee_id,
            'department': self.get_department_display(),
            'job_title': self.job_title,
            'phone_number': self.phone_number,
            'is_mfa_enabled': self.is_mfa_enabled,
            'is_verified': self.is_verified,
        }
