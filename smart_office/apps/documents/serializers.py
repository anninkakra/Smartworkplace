"""
Serializers for document and file management.
"""
from rest_framework import serializers
from .models import FileUpload, DocumentTemplate


class FileUploadSerializer(serializers.ModelSerializer):
    """Serializer for FileUpload."""
    uploader_name = serializers.CharField(source='uploader.get_full_name', read_only=True)
    file_size_mb = serializers.SerializerMethodField()
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = FileUpload
        fields = [
            'id', 'file', 'file_name', 'file_type', 'file_size',
            'file_size_mb', 'file_url', 'uploader', 'uploader_name',
            'uploaded_at', 'is_archived'
        ]
        read_only_fields = ['id', 'uploader', 'file_size', 'uploaded_at']

    def get_file_size_mb(self, obj):
        """Return file size in MB."""
        return obj.get_file_size_mb()

    def get_file_url(self, obj):
        """Return file URL."""
        return obj.get_file_url()


class FileUploadCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating file uploads."""
    
    class Meta:
        model = FileUpload
        fields = ['file', 'file_name', 'file_type']

    def create(self, validated_data):
        """Create file upload."""
        file_obj = validated_data['file']
        validated_data['file_size'] = file_obj.size
        validated_data['uploader'] = self.context['request'].user
        
        return FileUpload.objects.create(**validated_data)


class DocumentTemplateSerializer(serializers.ModelSerializer):
    """Serializer for DocumentTemplate."""
    
    class Meta:
        model = DocumentTemplate
        fields = [
            'id', 'name', 'description', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
