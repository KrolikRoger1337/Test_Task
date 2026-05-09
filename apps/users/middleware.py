import jwt
from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.utils.deprecation import MiddlewareMixin
from .models import User

class DisableCSRFForAPIMiddleware(MiddlewareMixin):
    """Отключает CSRF проверку для API эндпоинтов"""
    def process_request(self, request):
        if request.path.startswith('/api/'):
            setattr(request, '_dont_enforce_csrf_checks', True)

class JWTAuthenticationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
            try:
                payload = jwt.decode(token, settings.JWT_SECRET, algorithms=['HS256'])
                user_id = payload.get('user_id')
                request.user = User.objects.get(id=user_id, is_active=True)
            except (jwt.InvalidTokenError, jwt.ExpiredSignatureError, User.DoesNotExist):
                request.user = AnonymousUser()
        else:
            request.user = AnonymousUser()
