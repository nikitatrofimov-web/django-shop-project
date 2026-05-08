import time
from django.http import HttpResponseForbidden

class ThrottlingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.last_requests = {}
        self.rate_limit = 2.0

    def __call__(self, request):
        user_ip = request.META.get('REMOTE_ADDR')
        current_time = time.time()

        if user_ip in self.last_requests:
            last_request_time = self.last_requests[user_ip]
            if current_time - last_request_time < self.rate_limit:
                return HttpResponseForbidden("Слишком много запросов! Подождите немного.")

        self.last_requests[user_ip] = current_time

        response = self.get_response(request)
        return response