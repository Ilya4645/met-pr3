from . import views
from django.urls import path, re_path, include
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('auth/', include('django.contrib.auth.urls')),
    path('', views.index_view, name='index'),
    path('register/', views.register_view, name='register'),
]