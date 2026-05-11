from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
import re

def validate_phone_number(value):
    if not value.replace('+', '').isdigit() and value != '':
        raise ValidationError('Номер телефона должен содержать только цифры и знак +')
class CustomUser(AbstractUser):
    phone_number = models.CharField(validators=[validate_phone_number], max_length=15, blank=True, verbose_name="Номер телефона")
    email = models.EmailField(unique=True, verbose_name="Электронная почта")
    first_name = models.CharField(null=True, verbose_name="Имя")
    last_name = models.CharField(null=True, verbose_name="Фамилия")

    friends = models.ManyToManyField(
        'self',  # Связь с той же моделью (CustomUser)
        related_name='friend_of',  # Позволяет получать тех, кто добавил пользователя в друзья
        symmetrical=False,  # Не обязательно, но иногда полезно. Если True, A->B значит B->A.
        blank=True  # Можно иметь пустой список друзей
    )
    def __str__(self):
        return self.username

    def add_friend(self, user_to_add):
        """Добавляет пользователя в друзья."""
        if user_to_add and user_to_add != self:
            self.friends.add(user_to_add)
            user_to_add.friend_of.add(self)  # Взаимное добавление
            return True
        return False

    def remove_friend(self, user_to_remove):
        """Удаляет пользователя из друзей."""
        if user_to_remove and user_to_remove != self:
            self.friends.remove(user_to_remove)
            user_to_remove.friend_of.remove(self)
            return True
        return False

    def is_friend_with(self, other_user):
        """Проверяет, являются ли пользователи друзьями."""
        return self.friends.filter(pk=other_user.pk).exists()

# Create your models here.
