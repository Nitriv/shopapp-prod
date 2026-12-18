from django.shortcuts import render
from django.http import HttpResponse
from django.contrib.auth.views import LogoutView
from django.urls import reverse_lazy
from .forms import RegisterForm
from django.views.generic import CreateView
from .models import Profile
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from .models import Profile
from .forms import ProfileUpdateForm

# 1. Наследник для выхода (меняем страницу перенаправления)
class MyLogoutView(LogoutView):
    next_page = reverse_lazy('login')


# 2. Установка Cookie
def set_cookie_view(request):
    response = HttpResponse("Cookie 'my_cookie' успешно установлен! <a href='/auth/cookie/read/'>Прочитать</a>")
    response.set_cookie('my_cookie', 'Hello_From_Cookie', max_age=3600)
    return response

# 3. Чтение Cookie
def read_cookie_view(request):
    cookie_value = request.COOKIES.get('my_cookie', 'Кука не найдена или истекла')
    return HttpResponse(f"<h3>Значение Cookie:</h3><p>{cookie_value}</p><a href='/auth/cookie/set/'>Установить</a>")


# 4. Установка Session
def set_session_view(request):
    request.session['my_session_key'] = 'Hello_From_Session'
    return HttpResponse("Session 'my_session_key' успешно установлена! <a href='/auth/session/read/'>Прочитать</a>")


# 5. Чтение Session (с обработкой отсутствия)
def read_session_view(request):
    session_value = request.session.get('my_session_key', 'Данных в сессии нет')
    return HttpResponse(f"<h3>Значение Session:</h3><p>{session_value}</p><a href='/auth/session/set/'>Установить</a>")


# 6. View для регистрации
class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'myauth/register.html'
    success_url = reverse_lazy('login') # После регистрации кидаем на вход

    def form_valid(self, form):
        response = super().form_valid(form) # Сначала сохраняем юзера (создается объект form.instance)
        Profile.objects.create(user=self.object) # Создаем профиль для него
        return response

#==========================ПОЛЬЗОВАТЕЛИ=================================


# 1. Список всех пользователей
class UserListView(LoginRequiredMixin, ListView):
    model = User
    template_name = 'myauth/users_list.html'
    context_object_name = 'users'


# 2. Детали профиля (для любого пользователя)
class ProfileDetailView(LoginRequiredMixin, DetailView):
    model = Profile
    template_name = 'myauth/profile_detail.html'
    context_object_name = 'profile'


# 3. Страница About Me (свой профиль)
class AboutMeView(LoginRequiredMixin, DetailView):
    model = Profile
    template_name = 'myauth/about_me.html'

    def get_object(self, queryset=None):
        # Возвращаем профиль текущего пользователя
        return self.request.user.profile


# 4. Обновление профиля (с проверкой прав)
class ProfileUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Profile
    form_class = ProfileUpdateForm
    template_name = 'myauth/profile_form.html'

    # Куда перенаправить после сохранения (на страницу about-me)
    def get_success_url(self):
        return reverse_lazy('about_me')

    # ПРОВЕРКА ПРАВ (is_staff или владелец профиля)
    def test_func(self):
        profile = self.get_object()
        return self.request.user.is_staff or profile.user == self.request.user