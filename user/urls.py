from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .apis import UserRegisterApi, UserProfileApi

app_name = 'user'

urlpatterns = [
    path('login/', TokenObtainPairView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('register/', UserRegisterApi.as_view(), name='register'),
    path('profile/', UserProfileApi.as_view(), name='profile'),
]
