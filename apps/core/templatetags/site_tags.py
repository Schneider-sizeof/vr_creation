"""Small site-wide helpers."""
from django import template
from django.core.cache import cache
from django.utils.translation import get_language

register = template.Library()


@register.simple_tag
def service_url(slug_fr):
    """
    URL of the active service whose French slug is `slug_fr`, in the current
    language (translated slug). Returns '' when the service does not exist or
    is inactive, so templates can hide the link instead of producing a 404.
    """
    lang = get_language() or 'fr'
    key = f'service_url:{lang}:{slug_fr}'
    url = cache.get(key)
    if url is None:
        from apps.services.models import Service
        svc = Service.objects.filter(slug_fr=slug_fr, is_active=True).first() or \
            Service.objects.filter(slug=slug_fr, is_active=True).first()
        url = svc.get_absolute_url() if svc else ''
        cache.set(key, url, 300)
    return url


@register.simple_tag
def sectors_url():
    """URL of the sectors hub if at least one sector page is published in the
    current language, else '' (the hub returns 404 when empty)."""
    lang = get_language() or 'fr'
    key = f'sectors_url:{lang}'
    url = cache.get(key)
    if url is None:
        from django.urls import reverse
        from apps.sectors.models import SectorPage
        pages = SectorPage.objects.filter(status=SectorPage.STATUS_PUBLISHED)
        url = reverse('sectors:list') if any(p.is_available_in(lang) for p in pages) else ''
        cache.set(key, url, 300)
    return url
