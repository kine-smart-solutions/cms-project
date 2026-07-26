"""
JSON contact endpoint for the Next.js frontend.

Reachable only from inside the Docker network -- Caddy does not proxy /api/
to Django, so the browser always goes through the frontend's own
/api/contact route handler. That is why csrf_exempt is acceptable here:
there is no session, no authenticated user to protect, and no public origin
that can reach this view directly.
"""
import json

from django.db import connection
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import ContactForm
from .tasks import send_contact_notification


@csrf_exempt
@require_POST
def submit_contact_form_api(request):
    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"ok": False, "errors": {"__all__": ["Invalid JSON."]}}, status=400)

    form = ContactForm(payload)
    if not form.is_valid():
        # Honeypot trips land here too; the bot just sees a 400.
        return JsonResponse({"ok": False, "errors": form.errors}, status=400)

    submission = form.save()
    send_contact_notification.delay(connection.schema_name, submission.pk)
    return JsonResponse({"ok": True})
