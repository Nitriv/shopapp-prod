import time
from django.http import HttpResponse
from django.core.cache import cache


class ThrottlingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.rate_limit = 50  # Максимум запросов
        self.time_frame = 10  # За период в секунд

    def __call__(self, request):
        # Пропускаем админку и статику, чтобы не заблокировать самих себя
        if request.path.startswith('/admin/') or request.path.startswith('/static/'):
            return self.get_response(request)

        # Получаем IP-адрес
        ip_address = request.META.get('REMOTE_ADDR')

        # Ключ для кэша, уникальный для каждого IP
        cache_key = f'throttle_{ip_address}'

        # Получаем историю запросов из кэша (если нет, то пустой список)
        request_history = cache.get(cache_key, [])

        # Текущее время
        now = time.time()

        # Оставляем только те запросы, которые были сделаны недавно (за последние time_frame секунд)
        request_history = [t for t in request_history if now - t < self.time_frame]

        # Если количество запросов превысило лимит
        if len(request_history) >= self.rate_limit:
            return HttpResponse("Слишком много запросов. Попробуйте позже.", status=429)

        # Добавляем текущий запрос в историю
        request_history.append(now)

        # Сохраняем историю в кэш обратно на время time_frame
        cache.set(cache_key, request_history, timeout=self.time_frame)

        # Если всё ок — передаем запрос дальше (в view)
        return self.get_response(request)