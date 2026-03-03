"""
Models for document and file management.
Handles file uploads, storage, and PDF generation.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.validators import FileExtensionValidator

User = get_user_model()


class FileUpload(models.Model):
    """
    Model for storing uploaded files.
    Supports generic relations to any model (e.g., LeaveRequest).
    """
    FILE_TYPE_CHOICES = [
        ('pdf', 'PDF Document'),
        ('image', 'Image'),
        ('spreadsheet', 'Spreadsheet'),
        ('document', 'Document'),
        ('other', 'Other'),
    ]

    uploader = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='uploaded_files'
    )
    file = models.FileField(
        upload_to='documents/%Y/%m/%d/',
        help_text='File to upload'
    )
    file_name = models.CharField(
        max_length=255,
        help_text='Original file name'
    )
    file_type = models.CharField(
        max_length=20,
        choices=FILE_TYPE_CHOICES,
        default='other'
    )
    file_size = models.BigIntegerField(
        help_text='File size in bytes'
    )
    
    # Generic relation to any model (e.g., LeaveRequest, Employee)
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    object_id = models.PositiveIntegerField(null=True, blank=True)
    related_to = GenericForeignKey('content_type', 'object_id')
    
    # Timestamps
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_archived = models.BooleanField(default=False)

    class Meta:
        db_table = 'documents_fileupload'
        ordering = ['-uploaded_at']
        verbose_name = 'File Upload'
        verbose_name_plural = 'File Uploads'
        indexes = [
            models.Index(fields=['uploader', '-uploaded_at']),
            models.Index(fields=['content_type', 'object_id']),
        ]

    def __str__(self):
        return f'{self.file_name} - {self.uploader.username}'

    def get_file_url(self):
        """Get file URL (works with S3 or local storage)."""
        return self.file.url if self.file else None

    def get_file_size_mb(self):
        """Return file size in MB."""
        return round(self.file_size / (1024 * 1024), 2)


class DocumentTemplate(models.Model):
    """
    Templates for PDF generation (leave confirmations, reports, etc.).
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text='Template name (e.g., leave_confirmation)'
    )
    template_file = models.FileField(
        upload_to='templates/',
        help_text='HTML template file for PDF generation'
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'documents_template'
        ordering = ['name']
        verbose_name = 'Document Template'
        verbose_name_plural = 'Document Templates'

    def __str__(self):
        return self.name
