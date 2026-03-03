"""URLs for accounts app."""
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    UserRegistrationView, UserLoginView, UserProfileView,
    MFASetupView, LogoutView
)

app_name = 'accounts'

urlpatterns = [
    path('register/', UserRegistrationView.as_view({'post': 'create'}), name='register'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/me/', UserProfileView.as_view({'get': 'me', 'put': 'me', 'patch': 'me'}), name='profile'),
    path('profile/change-password/', UserProfileView.as_view({'post': 'change_password'}), name='change_password'),
    path('mfa/setup/', MFASetupView.as_view({'post': 'setup'}), name='mfa_setup'),
    path('mfa/verify/', MFASetupView.as_view({'post': 'verify'}), name='mfa_verify'),
    path('logout/', LogoutView.as_view({'post': 'logout'}), name='logout'),
]
