from django.http import HttpResponse


def has_admin_access(inner):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.is_superuser or request.user.is_admin:
                return inner(request, *args, **kwargs)
            else:
                return HttpResponse('not allowed', status=401)
        else:
            return HttpResponse('not allowed', status=401)

    return wrapper
