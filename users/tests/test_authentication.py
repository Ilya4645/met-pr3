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

    response = client.post(url, {'username': 'loginuser', 'password': 'password123'})

    assert response.status_code == 302  # Ожидаем редирект после успешного входа
    assert response.url == reverse('index')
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
def test_registration_redirects_to_login(client):
    """Проверяем, что после успешной регистрации происходит редирект на страницу входа."""
    url = reverse('register')
    response = client.post(url, {
        'username': 'redirectuser',
        'email': 'redirect@example.com',
        'first_name': 'One',
        'last_name': 'Two',
        'password1': 'password123',
        'password2': 'password123'
    })

    # assertRedirects проверяет не только статус, но и URL, отсутствие содержимого (по умолчанию)
    # и даже содержимое страницы, на которую произошел редирект (если указать fetch_redirect_response=True)
    assert response.status_code == 302  # Сначала убедимся, что это редирект

    expected_redirect_url = reverse('index')  # URL, куда должен произойти редирект

    from django.test.client import Client
    from django.test.utils import override_settings

    with override_settings(DEBUG=True):  # DEBUG=True может повлиять на render_template
        test_client = Client()
        registration_response = test_client.post(url, {
            'username': 'redirectuser',
            'email': 'redirect@example.com',
            'first_name': 'One',
            'last_name': 'Two',
            'password1': 'password123',
            'password2': 'password123'
        })


        assert registration_response.status_code == 302
        assert registration_response.url == expected_redirect_url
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

