from .models import get_active_notice


def active_notice(request):
    return {"active_notice": get_active_notice()}
