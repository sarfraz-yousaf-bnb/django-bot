# accounts/urls.py
from django.urls import path
from .views import SignupView, CustomLoginView, CustomLogoutView
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('signup/', SignupView.as_view(), name='signup'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    # path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
]   