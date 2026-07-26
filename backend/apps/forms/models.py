from django import forms
from django.db import models


class ContactSubmission(models.Model):
    """
    Every contact form submission is saved here first (so nothing is lost
    even if the outbound email fails), then a Celery task sends the
    notification email to the site admin asynchronously.
    """
    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)
    email_sent = models.BooleanField(default=False)

    # basic spam mitigation: honeypot field, never shown to real users.
    # Not saved to the DB long-term value, just used to catch bots at
    # submission time (see ContactForm.clean_honeypot below).
    honeypot = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.name} <{self.email}> — {self.submitted_at:%Y-%m-%d}"


class ContactForm(forms.ModelForm):
    honeypot = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = ContactSubmission
        fields = ["name", "email", "phone", "message", "honeypot"]

    def clean_honeypot(self):
        value = self.cleaned_data.get("honeypot")
        if value:
            raise forms.ValidationError("Spam detected.")
        return value
