from django import forms

from apps.contact.services.contact_notifier import ContactSubmission

HONEYPOT_FIELD_NAME = "website"


class ContactForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField(max_length=254)
    subject = forms.CharField(max_length=150)
    message = forms.CharField(max_length=5000, widget=forms.Textarea(attrs={"rows": 8}))
    # Honeypot: hidden from people by the template, so only bots fill it in.
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}),
    )

    def clean_subject(self) -> str:
        subject = self.cleaned_data["subject"]
        if "\n" in subject or "\r" in subject:
            raise forms.ValidationError("Subject must be a single line.")
        return subject

    @property
    def is_likely_spam(self) -> bool:
        return bool(self.cleaned_data.get(HONEYPOT_FIELD_NAME))

    def visible_fields_for_people(self):
        return [field for field in self if field.name != HONEYPOT_FIELD_NAME]

    def to_submission(self) -> ContactSubmission:
        return ContactSubmission(
            name=self.cleaned_data["name"],
            email=self.cleaned_data["email"],
            subject=self.cleaned_data["subject"],
            message=self.cleaned_data["message"],
        )
