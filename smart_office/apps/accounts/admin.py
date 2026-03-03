"""Admin configuration for accounts app."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """Custom user admin configuration."""
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Corporate Info', {
            'fields': ('employee_id', 'department', 'job_title', 'phone_number')
        }),
        ('Security', {
            'fields': ('is_mfa_enabled', 'is_verified')
        }),
    )
    
    list_display = [
        'username', 'email', 'first_name', 'last_name',
        'employee_id', 'department', 'is_mfa_enabled', 'is_verified'
    ]
    
    list_filter = BaseUserAdmin.list_filter + ('department', 'is_mfa_enabled', 'is_verified')
    
    search_fields = ['username', 'email', 'employee_id', 'first_name', 'last_name']
    
    ordering = ('-created_at',)
