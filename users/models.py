from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile
import re
import logging
logger = logging.getLogger('users.Models')
logger = logging.getLogger(__name__)

def validate_phone_number(value):
    if not value.replace('+', '').isdigit() and value != '':
        logger.warning("Попытка ввести некорректный номер телефона: %s", value)
        raise ValidationError('Номер телефона должен содержать только цифры и знак +')
class CustomUser(AbstractUser):
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name="Аватар")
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
            try:
                if not self.is_friend_with(user_to_add):  # Проверяем, не друзья ли они уже
                    self.friends.add(user_to_add)
                    user_to_add.friend_of.add(self)
                    logger.info("Пользователи %s и %s теперь друзья.", self.username, user_to_add.username)
                    return True
                else:
                    logger.info("Пользователь %s уже является другом %s. Попытка добавить снова.", self.username,
                                user_to_add.username)
                    return False
            except Exception as e:
                logger.error("Ошибка при добавлении в друзья между %s и %s: %s", self.username, user_to_add.username,
                             exc_info=True)
                return False
        return False

    def remove_friend(self, user_to_remove):
        """Удаляет пользователя из друзей."""
        if user_to_remove and user_to_remove != self:
            try:
                if self.is_friend_with(user_to_remove):  # Проверяем, являются ли они друзьями
                    self.friends.remove(user_to_remove)
                    user_to_remove.friend_of.remove(self)
                    logger.info("Пользователи %s и %s больше не друзья.", self.username, user_to_remove.username)
                    return True
                else:
                    logger.warning("Пользователь %s не является другом %s. Попытка удалить.", self.username,
                                   user_to_remove.username)
                    return False
            except Exception as e:
                logger.error("Ошибка при удалении из друзей между %s и %s: %s", self.username, user_to_remove.username,
                             exc_info=True)
                return False
        return False

    def is_friend_with(self, other_user):
        """Проверяет, являются ли пользователи друзьями."""
        return self.friends.filter(pk=other_user.pk).exists()

# Create your models here.
