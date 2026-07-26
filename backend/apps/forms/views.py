from django.db import connection
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.contrib import messages

from .models import ContactForm
from .tasks import send_contact_notification


@require_POST
def submit_contact_form(request):
    form = ContactForm(request.POST)
    if form.is_valid():
        submission = form.save()
        # Pass the current tenant's schema name so the worker (which runs
        # outside any request context) knows which client this belongs to.
        send_contact_notification.delay(connection.schema_name, submission.pk)
        messages.success(request, "Thanks — your message has been sent.")
    else:
        messages.error(request, "Please check the form and try again.")

    return redirect(request.META.get("HTTP_REFERER", "/"))
