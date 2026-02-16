from functools import wraps

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden


def role_required(*roles: str):
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped(request: HttpRequest, *args, **kwargs) -> HttpResponse:
            user = request.user
            if not user.is_authenticated:
                return HttpResponseForbidden("未登录")
            if roles and getattr(user, "role", None) not in roles:
                return HttpResponseForbidden("无权限访问")
            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator
