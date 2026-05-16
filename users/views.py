from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserChangeForm
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView, PasswordChangeDoneView, PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views import View
from .models import CustomUser
from .forms import CustomUserCreationForm, CustomUserChangeForm
import logging
from PIL import Image

logger = logging.getLogger(__name__)



def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()  # Сохраняет нового пользователя
                logging.info("User %s registered successfully.", user.username)
                login(request, user)
                return redirect('index')
            except Exception as e:
                # Логирование исключений при регистрации (например, проблемы с базой данных)
                logging.error("Error during registration of user %s: %s", form.cleaned_data.get('username', 'N/A'), e,
                              exc_info=True)
                # Не возвращаем пустой except - логируем ошибку
                return render(request, 'auth/register.html',
                              {'form': form, 'error': 'Произошла ошибка при регистрации. Попробуйте позже.'})
        else:
            logging.warning("Registration failed for username: %s due to form errors.",
                            form.cleaned_data.get('username', 'N/A'))
    else:
        form = CustomUserCreationForm() # Пустая форма для GET-запроса

    return render(request, 'registration/register.html', {'form': form})

class CustomLoginView(LoginView):
    template_name = 'registration/login.html'
    redirect_authenticated_user = True
    redirect_field_name = 'next'

    def get_success_url(self):
        return reverse_lazy('index')

class CustomLogoutView(LogoutView):
    # Перенаправление после выхода
    def get_next_page(self):
        return reverse_lazy('login')

class CustomPasswordChangeView(PasswordChangeView):
    template_name = 'registration/password_change_form.html' # Наш шаблон для смены пароля
    success_url = reverse_lazy('password_change_done') # Перенаправление после успешной смены

class CustomPasswordChangeDoneView(PasswordChangeDoneView):
    template_name = 'registration/password_change_done.html' # Наш шаблон: смена пароля прошла успешно

class CustomPasswordResetView(PasswordResetView):
    template_name = 'registration/password_reset_form.html' # Наш шаблон для запроса сброса
    email_template_name = 'registration/password_reset_email.html' # Шаблон письма для сброса
    subject_template_name = 'registration/password_reset_subject.txt' # Тема письма
    success_url = reverse_lazy('password_reset_done') # Перенаправление после отправки запроса

class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'registration/password_reset_done.html' # Наш шаблон: запрос на сброс отправлен

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'registration/password_reset_confirm.html' # Наш шаблон для ввода нового пароля
    success_url = reverse_lazy('password_reset_complete') # Перенаправление после успешного сброса

class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'registration/password_reset_complete.html' # Наш шаблон: сброс пароля завершен

def index_view(request):
    return render(request, 'index.html')


# --- Список всех пользователей ---
class UserListView(LoginRequiredMixin, View):
    template_name = 'users/user_list.html'

    def get(self, request):
        # Получаем всех пользователей, кроме текущего
        all_users = CustomUser.objects.exclude(pk=request.user.pk)

        # Список для хранения данных пользователей, включая флаги is_owner и is_friend
        user_list_data = []

        for user in all_users:
            # Определяем, является ли данный пользователь владельцем профиля
            is_owner = (user.pk == request.user.pk)

            # Определяем, является ли данный пользователь другом текущего пользователя
            # Используем ту же логику, что и в UserProfileView
            # Предполагаем, что у вас есть поле ManyToMany: user.friend_of
            is_friend = user.friend_of.filter(pk=request.user.pk).exists()

            # Добавляем словарь с пользователем и его статусами в список
            user_list_data.append({
                'user': user,
                'is_owner': is_owner,
                'is_friend': is_friend,
            })

        # Передаем список словарей в шаблон
        context = {
            'users': user_list_data,
        }
        return render(request, self.template_name, context)


class AddFriendView(LoginRequiredMixin, View):
    def post(self, request, pk):
        user_to_add = get_object_or_404(CustomUser, pk=pk)
        request.user.add_friend(user_to_add)  # Используем метод модели
        return redirect('profile', pk=pk)  # Или redirect('user_list')


class RemoveFriendView(LoginRequiredMixin, View):
    def post(self, request, pk):
        user_to_remove = get_object_or_404(CustomUser, pk=pk)
        request.user.remove_friend(user_to_remove)
        return redirect('profile', pk=pk)  # Или redirect('user_list')


# --- Обновление UserProfileView для показа друзей ---
class UserProfileView(LoginRequiredMixin, View):
    template_name = 'users/profile.html'

    def get(self, request, pk=None):
        user_pk = pk if pk else request.user.pk
        user = get_object_or_404(CustomUser, pk=user_pk)
        is_owner = (user.pk == request.user.pk)

        # Проверяем, является ли пользователь другом текущего пользователя
        # Note: We check if the *other* user is in *our* friends list.
        # Because of symmetrical=False=False, we need to check both ways if relationships are not guaranteed symmetric.
        # With symmetrical=False and mutual add_friend/remove_friend, it should be symmetric.
        # is_friend = request.user.is_friend_with(user) # Using the model method

        # Or directly using ManyToMany:
        is_friend = user.friend_of.filter(pk=request.user.pk).exists()  # Check if I am in their 'friend_of' list

        # --- Ограничение доступа к профилю ---
        # Аутентифицированный пользователь НЕ МОЖЕТ смотреть страницы незнакомых людей.
        # Это означает: можно смотреть свой профиль, профили друзей.
        # Нельзя смотреть профили незнакомых.
        if not is_owner and not is_friend:
            # Если хотите, чтобы незнакомец при переходе на профиль видел сообщение или перенаправлялся
            # return redirect('user_list') # Перенаправить на список пользователей
            # Или показать "доступ запрещен"
            return render(request, 'users/access_denied.html',
                          {'message': 'У вас нет доступа к профилю этого пользователя.'})

        # Если доступ разрешен (владелец или друг)
        return render(request, self.template_name, {
            'user_profile': user,
            'is_owner': is_owner,
            'is_friend': is_friend  # Передаем статус дружбы в шаблон
        })


# --- Обновление EditProfileView ---
# Если хотим, чтобы редактировать можно было ТОЛЬКО ВЛАДЕЛЬЦУ

class EditProfileView(LoginRequiredMixin, UserPassesTestMixin, View):
    template_name = 'users/edit_profile.html'
    form_class = CustomUserCreationForm

    def test_func(self):
        user_pk_from_url = self.kwargs.get('pk')  # Если pk есть в URL
        if user_pk_from_url:
            return CustomUser.objects.filter(pk=self.request.user.pk).exists()
        else:
            # Если pk нет в URL, предполагаем, что редактируем свой профиль
            return True
    def get_object(self):
        # Получаем пользователя для редактирования.
        # Если pk есть в URL - берем его, иначе - текущего пользователя.
        user_pk = self.kwargs.get('pk', self.request.user.pk)  # Сначала берем из URL, если нет - текущий
        return get_object_or_404(CustomUser, pk=user_pk)

    def get(self, request, *args, **kwargs):
        user = self.get_object()
        # Проверка, что пользователь может редактировать этот профиль (повторная, на всякий случай, хотя test_func есть)
        if not self.test_func():
            return redirect('access_denied')  # Или другой URL

        form = CustomUserChangeForm(instance=user)
        return render(request, self.template_name, {'form': form, 'user_profile': user})

    def post(self, request, *args, **kwargs):
        user = self.get_object()
        if not self.test_func():
            return redirect('access_denied')

        form = CustomUserChangeForm(request.POST, instance=user)
        if form.is_valid():
            try:
                avatar = request.FILES.get('avatar')
                if avatar:
                    try:
                        img = Image.open(avatar)
                        img.verify()

                        if avatar.content_type not in ['image/jpeg', 'image/png', 'image/gif']:
                            logging.warning("User %s tried to upload invalid image file type: %s", user.username,
                                            avatar.content_type)
                            messages.error(request,
                                           "Недопустимый тип файла. Пожалуйста, загрузите изображение (jpg, png, gif).")
                            # Не сохраняем, возвращаем форму с ошибкой
                            return render(request, self.template_name, {'form': form})
                        user = form.save(commit=False)
                        user.avatar = avatar
                        user.save()
                        return redirect('profile', pk=user.pk)  # Перенаправление на профиль отредактированного пользователя
                        logging.info("User %s updated profile and avatar.", user.username)
                        messages.success(request, "Профиль успешно обновлен.")
                        return redirect(reverse('profile', args=[user.username]))

                    except Image.UnidentifiedImageError:
                        logging.warning("User %s tried to upload a non-image file as avatar: %s", user.username, avatar.name)
                        messages.error(request, "Выбранный файл не является изображением. Пожалуйста, загрузите файл изображения.")
                        return render(request, self.template_name, {'form': form})

                    except Exception as img_error:  # Ловим другие ошибки при работе с Pillow
                        logging.error("Error processing avatar upload for user %s: %s", user.username, img_error, exc_info=True)
                        messages.error(request, "Произошла ошибка при обработке аватара.")
                        return render(request, self.template_name, {'form': form})

                else:
                    form.save()
                    logging.info("User %s updated profile (no avatar change).", user.username)
                    messages.success(request, "Профиль успешно обновлен.")
                    return redirect('profile', pk=user.pk)

            except Exception as e:
                # Логирование других исключений при сохранении профиля
                logging.error("Error updating profile for user %s: %s", user.username, e, exc_info=True)
                messages.error(request, "Произошла ошибка при обновлении профиля.")
                return render(request, self.template_name, {'form': form})
        else:
            # Ошибка валидации формы
            logging.warning("Profile update failed for user %s due to form errors.", request.user.username)
            return render(request, self.template_name, {'form': form})

        return render(request, self.template_name, {'form': form, 'user_profile': user})
# Create your views here.
