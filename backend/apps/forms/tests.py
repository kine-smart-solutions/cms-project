"""
Contact pipeline: submission -> stored -> notification email.

Covers the bug this replaced: a blank contact_email made send_mail return 0
without contacting SMTP (Django drops falsy recipients), raising nothing, so
enquiries were marked as emailed while nobody was ever notified.

Note: settings are overridden with `self.settings(...)` rather than the
@override_settings decorator -- django-tenants' TenantTestCase does not apply
class-level overrides. Django's test runner swaps in the locmem email backend
by itself, so mail.outbox works without configuring it.
"""
from django.core import mail
from django_tenants.test.cases import TenantTestCase
from wagtail.models import Site

from apps.forms.models import ContactForm, ContactSubmission
from apps.forms.tasks import send_contact_notification
from apps.sitesettings.models import ThemeSettings


class ContactFormValidationTests(TenantTestCase):
    def test_honeypot_rejects_bots(self):
        form = ContactForm({
            "name": "Bot", "email": "bot@example.com",
            "message": "spam", "honeypot": "filled-in",
        })
        self.assertFalse(form.is_valid())
        self.assertIn("honeypot", form.errors)

    def test_valid_submission_is_accepted(self):
        form = ContactForm({
            "name": "Real Person", "email": "person@example.com",
            "phone": "", "message": "Hello", "honeypot": "",
        })
        self.assertTrue(form.is_valid(), form.errors)

    def test_invalid_email_rejected(self):
        form = ContactForm({
            "name": "X", "email": "not-an-email", "message": "hi", "honeypot": "",
        })
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)


class ContactNotificationTests(TenantTestCase):
    def setUp(self):
        super().setUp()
        mail.outbox = []
        self.submission = ContactSubmission.objects.create(
            name="Asha", email="asha@example.com", message="No water since Tuesday.",
        )

    def _theme(self, contact_email):
        # ThemeSettings is a Wagtail BaseSiteSetting, so it needs its Site.
        theme = ThemeSettings.for_site(Site.objects.first())
        theme.contact_email = contact_email
        theme.save()
        return theme

    def _run(self):
        return send_contact_notification.apply(
            args=[self.tenant.schema_name, self.submission.pk]
        )

    def test_email_goes_to_the_tenants_own_address(self):
        self._theme("board@bwsmb.example")
        with self.settings(DEFAULT_FROM_EMAIL="no-reply@example.com"):
            self._run()

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["board@bwsmb.example"])
        self.submission.refresh_from_db()
        self.assertTrue(self.submission.email_sent)

    def test_blank_contact_email_falls_back_rather_than_vanishing(self):
        # Wagtail auto-creates ThemeSettings with contact_email='' -- the
        # notification must still go somewhere.
        self._theme("")
        with self.settings(DEFAULT_FROM_EMAIL="no-reply@example.com"):
            self._run()

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["no-reply@example.com"])

    def test_unsendable_notification_is_not_recorded_as_sent(self):
        # The regression: no recipient anywhere. Django returns 0 from
        # send_mail without raising, so email_sent must NOT be set -- the
        # submission is still stored and the task fails loudly instead.
        self._theme("")
        with self.settings(DEFAULT_FROM_EMAIL=""):
            result = self._run()

        self.assertEqual(len(mail.outbox), 0)
        self.submission.refresh_from_db()
        self.assertFalse(self.submission.email_sent)
        self.assertNotEqual(result.state, "SUCCESS")

    def test_submission_survives_a_failed_notification(self):
        self._theme("")
        with self.settings(DEFAULT_FROM_EMAIL=""):
            self._run()
        # Nothing is lost even when the email cannot go out.
        self.assertTrue(ContactSubmission.objects.filter(pk=self.submission.pk).exists())
