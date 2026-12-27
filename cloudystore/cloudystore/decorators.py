from functools import wraps
from django.http import HttpResponseForbidden, HttpResponseRedirect


def login_required_custom(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.session.get("u_id"):
            return HttpResponseRedirect('/login/login/')
        return view_func(request, *args, **kwargs)
    return _wrapped


def admin_required_custom(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.session.get("u_id"):
            return HttpResponseRedirect('/login/login/')
        if request.session.get("u_type") != "admin":
            return HttpResponseForbidden("Admin access required.")
        return view_func(request, *args, **kwargs)
    return _wrapped
