from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django_tenants.utils import schema_context


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_contact_notification(self, schema_name, submission_id):
    """
    Runs in the Celery worker process, which has no tenant context of its
    own -- schema_context() switches into the correct tenant's schema so
    we read the right ContactSubmission row and that tenant's own
    ThemeSettings.contact_email (each client's submissions go to THEIR
    inbox, never mixed up).
    """
    from apps.forms.models import ContactSubmission
    from apps.sitesettings.models import ThemeSettings

    with schema_context(schema_name):
        try:
            submission = ContactSubmission.objects.get(pk=submission_id)
        except ContactSubmission.DoesNotExist:
            return

        theme = ThemeSettings.objects.first()
        # `or` rather than just checking for a missing theme: Wagtail auto-creates
        # the ThemeSettings row with contact_email='' the first time it's read, so
        # the row usually exists but the address is blank until someone fills it in.
        admin_email = (theme.contact_email if theme else "") or settings.DEFAULT_FROM_EMAIL

        try:
            sent = send_mail(
                subject=f"New contact form submission from {submission.name}",
                message=(
                    f"Name: {submission.name}\n"
                    f"Email: {submission.email}\n"
                    f"Phone: {submission.phone}\n\n"
                    f"Message:\n{submission.message}"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[admin_email],
                fail_silently=False,
            )
            # Django drops falsy addresses from recipients() and then returns 0
            # WITHOUT contacting the SMTP server -- no exception. Without this
            # check a blank contact_email silently marks the enquiry as emailed
            # while nobody is ever notified.
            if not sent:
                raise ValueError(
                    f"Contact notification for submission {submission_id} was not "
                    f"delivered: recipient {admin_email!r} is blank or invalid. "
                    f"Set contact_email in the site's Theme settings."
                )
            submission.email_sent = True
            submission.save(update_fields=["email_sent"])
        except Exception as exc:
            raise self.retry(exc=exc)
