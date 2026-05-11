from . import views
from django.urls import path, re_path, include
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('auth/', include('django.contrib.auth.urls')),
    path('', views.index_view, name='index'),
    path('register/', views.register_view, name='register'),
    path('profile/<int:pk>/', views.UserProfileView.as_view(), name='profile'),
    path('my-profile/', views.UserProfileView.as_view(), name='my_profile'),
    # Редактирование профиля
    path('my-profile/edit/', views.EditProfileView.as_view(), name='edit_profile'),
    # Список пользователей
    path('users/', views.UserListView.as_view(), name='user_list'),
    # Друзья
    path('add_friend/<int:pk>/', views.AddFriendView.as_view(), name='add_friend'),
    path('remove_friend/<int:pk>/', views.RemoveFriendView.as_view(), name='remove_friend'),
]