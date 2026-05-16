import pytest
from django.urls import reverse
from django.core.exceptions import ValidationError
from users.models import CustomUser, validate_phone_number  # Импортируйте вашу модель


# --- Тесты на регистрацию ---

# Параметризация для разных сценариев регистрации
@pytest.mark.parametrize("username, email, first_name, last_name, password, expected_status", [
    ("newuser33322", "newuser1@example.com", "Name", "Family", "Password123", 302),  # Успех, ожидаем редирект
    ("existinguser", "existing@example.com", "Имя", "Фамилия", "password123", 200),
    # Имя пользователя уже существует (ожидаем ошибку, форма не валидна - 200OK)
    ("user2", "invalid-email", "Имя", "Фамилия", "password123", 200),  # Некорректный email (ожидаем ошибку)
    ("user3", "user3@example.com", "Имя", "Фамилия", "short",  200),  # Слишком короткий пароль (если есть валидация)
    ("", "user4@example.com", "Имя", "Фамилия", "password123", 200),  # Пустое имя пользователя
])

@pytest.mark.django_db(True)
def test_user_registration(client, create_user, username, email, first_name, last_name, password, expected_status):
    """
    Тестирует процесс регистрации пользователя.
    """
    # Создаем пользователя, который уже существует, для теста на уникальность
    existing_user = create_user(username="user123", email="212@2.2.ru")

    url = reverse('register')

    response = client.post(url, {
        'username': username,
        'email': email,
        'first_name': first_name,
        'last_name': last_name,
        'password1': password,
        'password2': password,
    })

    if expected_status == 302:  # Ожидаем успешную регистрацию и редирект
        assert response.status_code == 302
        # Проверяем, что пользователь создан
        assert CustomUser.objects.filter(username=username).exists()
        # Проверяем, что редирект на нужную страницу
        assert response.url == reverse('index')
    else:  # Ожидаем ошибку валидации
        assert response.status_code == expected_status
        # Проверяем, что пользователь не был создан
        assert not CustomUser.objects.filter(username=username).exists()
        form = response.context.get('form')
        assert form is not None, "Отсутствует форма в контексте ответа."


@pytest.mark.django_db(True)
def test_registration_empty_fields(client):
    url = reverse('register')
    response = client.post(url, {'username': '', 'email': '', 'password': '', 'password_2': ''})
    assert response.status_code == 200  # Ожидаем, что форма вернется с ошибками
    assert not CustomUser.objects.filter(username='').exists()

@pytest.mark.django_db(True)
def test_user_login(client, create_user):
    """Тестирование успешного входа пользователя."""
    user = create_user(username='loginuser', password='password123')
    url = reverse('login')
    url2 = reverse('index')

    response = client.post(url, {'username': 'loginuser', 'password': 'password123'})

    client.assertRedirects(response, url2, status_code=302, target_status_code=200)

@pytest.mark.django_db(True)
def test_user_login_invalid_credentials(client, create_user):
    """Тестирование входа с некорректными данными."""
    user = create_user(username='loginuser', password='correctpassword')
    url = reverse('login')

    response = client.post(url, {'username': 'loginuser', 'password': 'wrongpassword'})
    assert response.status_code == 200  # Ожидаем, что форма вернется с ошибками
    # Проверяем, что пользователь не аутентифицирован
    assert '_auth_user_id' not in client.session

@pytest.mark.django_db(True)
def test_user_logout(logged_in_user):
    """Тестирование выхода пользователя."""
    user, client = logged_in_user
    url = reverse('logout')
    response = client.post(url)
    assert response.status_code == 200  # Ожидаем редирект после выхода
    assert '_auth_user_id' not in client.session

@pytest.mark.django_db(True)
def test_access_to_protected_page_logged_in(logged_in_user):
    user, client = logged_in_user
    url = reverse('user_list')
    response = client.get(url)
    assert response.status_code == 200

@pytest.mark.django_db(True)
def test_access_to_protected_page_not_logged_in(client):
    """Тестирование доступа к защищенной странице для неаутентифицированного пользователя."""
    url = reverse('user_list')
    response = client.get(url)
    assert response.status_code == 302
    assert response.url == f"{reverse('login')}?next={url}"


def test_access_to_public_page(client):
    url = reverse('index')
    response = client.get(url)
    assert response.status_code == 200

@pytest.mark.django_db(True)
def test_redirects_to_login(self):
    """Проверяем, что после успешного входа происходит редирект на главную страницу."""
    self.client = Client()
    self.login_url = reverse('login')
    self.index_url = reverse('index')
    login_data = {
        'username': 'user',
        'password': 'Palo2004',
    }
    response = self.client.post(self.login_url, login_data, follow=False)
    self.assertRedirects(response, self.index_url, status_code=302, target_status_code=200)

def test_validate_phone_number_valid():
    """Тестирует валидный номер телефона."""
    validate_phone_number('+1234567890')
    validate_phone_number('1234567890')
    validate_phone_number('')

def test_validate_phone_number_invalid():
    """Тестирует невалидный номер телефона, ожидая ValidationError."""
    with pytest.raises(ValidationError) as excinfo:
        validate_phone_number('abc-123')
    assert 'содержать только цифры и знак +' in str(excinfo.value)

