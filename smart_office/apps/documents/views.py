"""
Views for document and file management.
Handles file uploads, storage, and retrieval.
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from django.contrib.contenttypes.models import ContentType
from .models import FileUpload, DocumentTemplate
from .serializers import FileUploadSerializer, FileUploadCreateSerializer, DocumentTemplateSerializer


def get_response_envelope(status_code, data=None, message=''):
    """Standard response envelope."""
    return {
        'status': 'success' if 200 <= status_code < 300 else 'error',
        'data': data,
        'message': message,
    }


class FileUploadViewSet(viewsets.ModelViewSet):
    """
    ViewSet for file uploads and management.
    Supports local storage and S3/GCS via django-storages.
    """
    serializer_class = FileUploadSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['-uploaded_at', 'file_name']
    parser_classes = (MultiPartParser, FormParser)

    def get_queryset(self):
        """Get user's files and files related to them."""
        user = self.request.user
        if user.is_staff:
            return FileUpload.objects.all()
        return FileUpload.objects.filter(uploader=user)

    def get_serializer_class(self):
        """Use different serializer for create."""
        if self.action == 'create':
            return FileUploadCreateSerializer
        return FileUploadSerializer

    def create(self, request, *args, **kwargs):
        """Upload a new file."""
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        
        file_upload = serializer.save()
        
        response_serializer = FileUploadSerializer(file_upload)
        return Response(
            get_response_envelope(
                status.HTTP_201_CREATED,
                response_serializer.data,
                'File uploaded successfully.'
            ),
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['get'])
    def my_files(self, request):
        """Get current user's files."""
        queryset = self.get_queryset()
        
        # Filter by file type if provided
        file_type = request.query_params.get('file_type')
        if file_type:
            queryset = queryset.filter(file_type=file_type)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(
            get_response_envelope(status.HTTP_200_OK, serializer.data)
        )

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Download a file."""
        file_upload = self.get_object()
        
        # Check permission
        if file_upload.uploader != request.user and not request.user.is_staff:
            return Response(
                get_response_envelope(
                    status.HTTP_403_FORBIDDEN,
                    None,
                    'Permission denied.'
                ),
                status=status.HTTP_403_FORBIDDEN
            )
        
        if not file_upload.file:
            return Response(
                get_response_envelope(
                    status.HTTP_404_NOT_FOUND,
                    None,
                    'File not found.'
                ),
                status=status.HTTP_404_NOT_FOUND
            )
        
        return Response(
            get_response_envelope(
                status.HTTP_200_OK,
                {'download_url': file_upload.get_file_url()},
                'Download link generated.'
            )
        )

    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None):
        """Archive a file."""
        file_upload = self.get_object()
        
        if file_upload.uploader != request.user and not request.user.is_staff:
            return Response(
                get_response_envelope(
                    status.HTTP_403_FORBIDDEN,
                    None,
                    'Permission denied.'
                ),
                status=status.HTTP_403_FORBIDDEN
            )
        
        file_upload.is_archived = True
        file_upload.save()
        
        serializer = self.get_serializer(file_upload)
        return Response(
            get_response_envelope(
                status.HTTP_200_OK,
                serializer.data,
                'File archived.'
            )
        )

    @action(detail=True, methods=['post'])
    def restore(self, request, pk=None):
        """Restore an archived file."""
        file_upload = self.get_object()
        
        if file_upload.uploader != request.user and not request.user.is_staff:
            return Response(
                get_response_envelope(
                    status.HTTP_403_FORBIDDEN,
                    None,
                    'Permission denied.'
                ),
                status=status.HTTP_403_FORBIDDEN
            )
        
        file_upload.is_archived = False
        file_upload.save()
        
        serializer = self.get_serializer(file_upload)
        return Response(
            get_response_envelope(
                status.HTTP_200_OK,
                serializer.data,
                'File restored.'
            )
        )


class DocumentTemplateViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for document templates.
    Admin only.
    """
    queryset = DocumentTemplate.objects.filter(is_active=True)
    serializer_class = DocumentTemplateSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['is_active']
    search_fields = ['name', 'description']
