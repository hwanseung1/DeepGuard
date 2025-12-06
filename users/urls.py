from django.urls import path
from .views import RegisterView, LoginView, UserProfileView, UserApproveView, LogoutView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('approve/<int:pk>/', UserApproveView.as_view(), name='approve'),
    path('logout/', LogoutView.as_view(), name='logout'),
]