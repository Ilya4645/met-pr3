import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model

# Получаем модель пользователя
User = get_user_model()

# --- Фикстуры ---

@pytest.fixture
def client():
    """Предоставляет тестовый клиент Django."""
    from django.test.client import Client
    return Client()

@pytest.fixture
def create_user():
    """Фикстура для создания тестового пользователя."""
    def _create_user(username='testuser', password='password123', email='test@example.com', **kwargs):
        user = User.objects.create_user(username=username, password=password, email=email, **kwargs)
        return user
    return _create_user

@pytest.fixture
def logged_in_user(client, create_user):
    """Фикстура для создания и логина пользователя."""
    user = create_user()
    client.login(username=user.username, password='password123')
    return user, client

# Если у вас есть админ
@pytest.fixture
def admin_user(create_user):
    """Фикстура для создания админ-пользователя."""
    user = create_user(is_staff=True, is_superuser=True)
    return user

@pytest.fixture
def logged_in_admin(client, admin_user):
    """Фикстура для логина админ-пользователя."""
    client.login(username=admin_user.username, password='password123')
    return admin_user, client