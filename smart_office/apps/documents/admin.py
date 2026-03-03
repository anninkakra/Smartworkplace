"""Admin configuration for documents app."""
from django.contrib import admin
from .models import FileUpload, DocumentTemplate


@admin.register(FileUpload)
class FileUploadAdmin(admin.ModelAdmin):
    """Admin for FileUpload model."""
    list_display = ['file_name', 'uploader', 'file_type', 'get_file_size_mb', 'uploaded_at', 'is_archived']
    list_filter = ['file_type', 'uploaded_at', 'is_archived']
    search_fields = ['file_name', 'uploader__username']
    readonly_fields = ['uploaded_at', 'uploader']
    
    def get_file_size_mb(self, obj):
        """Display file size in MB."""
        return f'{obj.get_file_size_mb()} MB'
    get_file_size_mb.short_description = 'Size'


@admin.register(DocumentTemplate)
class DocumentTemplateAdmin(admin.ModelAdmin):
    """Admin for DocumentTemplate model."""
    list_display = ['name', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
