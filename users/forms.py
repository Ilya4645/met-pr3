from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import CustomUser # Импортируем нашу кастомную модель
import logging

logger = logging.getLogger(__name__)

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'phone_number', 'password1', 'password2', 'avatar')

        labels = {
            'username': 'Логин',
            'password1': 'Пароль',
            'password2': 'Повторите пароль',
        }
        error_messages = {
            "username": {
                "unique": u"Пользователь с таким именем уже существует.",
                "max_length": u"Имя пользователя не может быть длиннее %(limit_value)d символов.",
                "required": u"Имя пользователя обязательно для заполнения.",
            },
            "email": {
                "unique": u"Данная почта уже зарегистрирована",
                "invalid": u"Некорректный email адрес.",
                "required": u"Email адрес обязательно для заполнения.",
            },
        }

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'phone_number', 'avatar')

        labels = {
            'username': 'Логин',
        }