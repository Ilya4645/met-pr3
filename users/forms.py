from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser # Импортируем нашу кастомную модель

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email')

    phone_number = forms.CharField(max_length=15, required=False)