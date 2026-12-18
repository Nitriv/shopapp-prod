from django.db import models
from django.contrib.auth.models import User

# Кастомная функция для пути загрузки
def user_avatar_path(instance, filename):
    return f'avatars/user_{instance.user.pk}/{filename}'

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, null=True, verbose_name="О себе")
    avatar = models.ImageField(upload_to=user_avatar_path, blank=True, null=True, verbose_name="Аватар")

    def __str__(self):
        return f"Профиль {self.user.username}"