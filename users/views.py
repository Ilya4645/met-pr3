from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView, PasswordChangeDoneView, PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
from django.contrib.auth.mixins import LoginRequiredMixin # Для страниц, требующих логина

from .forms import CustomUserCreationForm

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save() # Сохраняет нового пользователя
            # Опционально: залогинить пользователя сразу после регистрации
            # login(request, user) # Потребуется импортировать login из django.contrib.auth.

            # Перенаправить на страницу логина или главную страницу
            return redirect('login') # Используем имя URL-шаблона login
    else:
        form = CustomUserCreationForm() # Пустая форма для GET-запроса

    return render(request, 'registration/register.html', {'form': form})

class CustomLoginView(LoginView):
    template_name = 'registration/login.html' # Указываем наш кастомный шаблон
    redirect_authenticated_user = True # Перенаправлять, если пользователь уже залогинен
    redirect_field_name = 'next' # Поле для перенаправления после логина (если есть в URL)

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
# Create your views here.
