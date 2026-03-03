"""
Common exception handler for API responses.
Provides consistent error response format across all endpoints.
"""
from rest_framework.views import exception_handler
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Custom exception handler that wraps exceptions in response envelope.
    """
    response = exception_handler(exc, context)
    
    if response is not None:
        # Wrap response in standard envelope
        custom_response_data = {
            'status': 'error',
            'data': None,
            'message': response.data.get('detail', 'An error occurred.') if isinstance(response.data, dict) else str(response.data),
        }
        
        # Include detail errors if available
        if isinstance(response.data, dict) and response.data.get('detail') is None:
            # This is validation error or other structured error
            custom_response_data['data'] = response.data
        
        response.data = custom_response_data
    
    return response
