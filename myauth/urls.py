from django.urls import path
from django.contrib.auth.views import LoginView
from . import views
from .views import RegisterView, ProfileDetailView, AboutMeView, ProfileUpdateView, UserListView


urlpatterns = [
    # === АУТЕНТИФИКАЦИЯ ===
    path('login/', LoginView.as_view(
        template_name='myauth/login.html',
        redirect_authenticated_user=True       
    ), name='login'),

    path('logout/', views.MyLogoutView.as_view(), name='logout'),
    path('register/', RegisterView.as_view(), name='register'),

    # === COOKIES ===
    path('cookie/set/', views.set_cookie_view, name='cookie_set'),
    path('cookie/read/', views.read_cookie_view, name='cookie_read'),

    # === SESSIONS ===
    path('session/set/', views.set_session_view, name='session_set'),
    path('session/read/', views.read_session_view, name='session_read'),

    # === Users ===
    path('users/', UserListView.as_view(), name='users_list'),
    path('about-me/', AboutMeView.as_view(), name='about_me'),
    path('profile/<int:pk>/', ProfileDetailView.as_view(), name='profile_detail'),
    path('profile/<int:pk>/update/', ProfileUpdateView.as_view(), name='profile_update'),

]