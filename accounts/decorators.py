from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

def teacher_or_admin_required(view_func):
    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        user = request.user
        # Acepta docentes, administradores y superadministradores
        is_doc = getattr(user, "is_docente", lambda: False)()
        is_adm = getattr(user, "is_admin", lambda: False)()
        # También deja pasar superusuarios de Django
        if is_doc or is_adm or user.is_superuser:
            return view_func(request, *args, **kwargs)
        raise PermissionDenied("No tienes permisos para acceder aquí.")
    return _wrapped
