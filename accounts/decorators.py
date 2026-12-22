from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(*allowed_roles):
    """Restrict view access to authenticated users with matching roles."""

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            user = request.user
            if user.is_superuser or user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied("You do not have permission to access this page.")

        return _wrapped

    return decorator


def buyer_required(view_func):
    return role_required("BUYER")(view_func)


def seller_required(view_func):
    return role_required("SELLER")(view_func)


def admin_required(view_func):
    return role_required("ADMIN")(view_func)
