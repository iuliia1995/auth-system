from django.http import JsonResponse
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed
from .models import UserRole, AccessRoleRule, BusinessElement

class PermissionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Здесь можно проверять права доступа к ресурсам на основе URL или view
        # Пока пропустим для упрощения, так как в задании требуется реализовать проверку
        # В следующих шагах добавим логику
        return self.get_response(request)