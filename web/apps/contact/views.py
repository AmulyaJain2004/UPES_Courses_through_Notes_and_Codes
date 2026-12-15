"""
HTTP layer only: rate limit, validate the form, hand the submission to the
notifier, then redirect so a refresh can't send it twice.
"""

import logging

from django.conf import settings
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView

from apps.contact.exceptions import ContactDeliveryError
from apps.contact.forms import ContactForm
from apps.contact.services.contact_notifier import ContactNotifier
from apps.core.http import client_ip
from apps.core.services.rate_limiter import RateLimit, RateLimiter

logger = logging.getLogger(__name__)

RATE_LIMITED_MESSAGE = "Too many messages from your connection. Please try again later."


class ContactView(FormView):
    template_name = "contact/form.html"
    form_class = ContactForm
    success_url = reverse_lazy("contact:sent")
    contact_notifier_factory = staticmethod(ContactNotifier.from_settings)

    def post(self, request, *args, **kwargs):
        limiter = RateLimiter(
            scope="contact", rate=RateLimit.parse(settings.CONTACT_SUBMISSION_RATE)
        )
        if not limiter.allow(client_ip(request)):
            return self._render_with_error(self.get_form(), RATE_LIMITED_MESSAGE, status=429)
        return super().post(request, *args, **kwargs)

    def form_valid(self, form: ContactForm):
        if form.is_likely_spam:
            # Same outcome as a real message, so bots can't tell they were filtered.
            logger.info("Dropped contact submission that filled the honeypot field")
            return HttpResponseRedirect(self.get_success_url())
        try:
            self.contact_notifier_factory().notify(form.to_submission())
        except ContactDeliveryError as error:
            return self._render_with_error(form, error.public_message, status=503)
        return HttpResponseRedirect(self.get_success_url())

    def _render_with_error(self, form: ContactForm, message: str, status: int):
        form.add_error(None, message)
        return self.render_to_response(self.get_context_data(form=form), status=status)


class ContactSentView(TemplateView):
    template_name = "contact/sent.html"
