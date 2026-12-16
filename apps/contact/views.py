"""
Contact views with rate limiting, honeypot and time-based anti-spam protection.
"""
import time
import logging

logger = logging.getLogger(__name__)
from django.conf import settings
from django.shortcuts import render, redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import get_language, gettext_lazy as _

from .forms import ContactForm
from .emails import send_contact_submission_emails
from apps.seo.models import PageSEO


def _check_rate_limit(request):
    """Session-based rate limiting for contact form."""
    now = time.time()
    submissions = request.session.get('contact_submissions', [])

    # Remove old entries
    window = settings.CONTACT_RATE_LIMIT_SECONDS
    submissions = [ts for ts in submissions if now - ts < window]

    if len(submissions) >= settings.CONTACT_RATE_LIMIT_MAX:
        return False

    submissions.append(now)
    request.session['contact_submissions'] = submissions
    return True


def _initial_attribution(request):
    """
    Pre-fill hidden attribution fields from the current request only: query
    parameters (?service=, ?secteur=, ?page=, utm_*) and the same-site page
    that sent the visitor to the form. No cookie is set here.
    """
    from .models import ContactSubmission
    initial = {}
    get = request.GET
    sector = get.get('secteur') or get.get('sector')
    if sector and sector in dict(ContactSubmission.SECTOR_CHOICES):
        initial['sector'] = sector
    if get.get('service'):
        initial['service_interest'] = get['service'][:120]
    if get.get('page'):
        initial['sector_page'] = get['page'][:120]
    for key in ('utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'):
        if get.get(key):
            initial[key] = get[key][:150]
    ref = request.META.get('HTTP_REFERER', '')
    if ref:
        if url_has_allowed_host_and_scheme(ref, allowed_hosts={request.get_host()}):
            initial['source_page'] = ref[:500]
        else:
            initial['referrer'] = ref[:500]
    return initial


def contact_view(request):
    """Contact form page with honeypot, timestamp verification and rate limiting."""
    if request.method == 'POST':
        form = ContactForm(request.POST)

        if not _check_rate_limit(request):
            form.add_error(None, _(
                'Vous avez envoyé trop de messages. Veuillez réessayer dans quelques minutes.'
            ))
        elif form.is_valid():
            submission = form.save(commit=False)
            submission.language = (get_language() or '')[:5]
            submission.save()

            # One-shot flag: the confirmation page pushes `generate_lead`
            # only once, after a real, saved submission. No personal data.
            request.session['vr_lead_event'] = {
                'form_id': 'contact',
                'lead_sector': submission.sector or '',
                'lead_service': submission.service_interest or '',
                'sector_page': submission.sector_page or '',
                'language': submission.language,
            }

            # Send both Admin Notification and Client Confirmation emails (Modern, text-only HTML + plain-text)
            try:
                send_contact_submission_emails(submission)
            except Exception as e:
                logger.error("Failed to send contact emails: %s", e)

            return redirect(reverse('contact:confirmation'))
    else:
        form = ContactForm(initial=_initial_attribution(request))

    try:
        page_seo = PageSEO.objects.get(page_identifier='contact')
    except PageSEO.DoesNotExist:
        page_seo = None

    return render(request, 'contact/contact.html', {
        'form': form,
        'page_seo': page_seo,
        'page_identifier': 'contact',
    })


def contact_confirmation(request):
    """Thank you page after form submission."""
    return render(request, 'contact/confirmation.html', {
        'page_identifier': 'contact_confirmation',
        'noindex': True,
        'no_alternates': True,
        'lead_event': request.session.pop('vr_lead_event', None),
    })
