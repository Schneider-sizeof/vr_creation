from django.db.models import Q
from django.http import Http404
from django.shortcuts import render
from django.utils import translation

from apps.seo.i18n import canonical_redirect
from apps.seo.models import PageSEO

from .models import SectorPage


def available_pages():
    lang = translation.get_language() or 'fr'
    pages = SectorPage.objects.filter(status=SectorPage.STATUS_PUBLISHED)
    return [p for p in pages if p.is_available_in(lang)]


def sector_list(request):
    pages = available_pages()
    if not pages:
        # No published sector page in this language yet: no thin/empty page.
        raise Http404('No sector page published')
    return render(request, 'sectors/sector_list.html', {
        'sector_pages': pages,
        'page_seo': PageSEO.objects.filter(page_identifier='sectors').first(),
        'page_identifier': 'sectors',
    })


def sector_detail(request, slug):
    lang = translation.get_language() or 'fr'
    page = SectorPage.objects.filter(Q(slug_fr=slug) | Q(slug_en=slug) | Q(slug_ar=slug)).first()
    if page is None:
        raise Http404('Sector page not found')
    preview = False
    if not page.is_available_in(lang):
        # Draft / untranslated: staff-only preview, never indexed.
        if not (request.user.is_authenticated and request.user.is_staff):
            raise Http404('Sector page not published')
        preview = True
    else:
        redirect = canonical_redirect(request, page)
        if redirect:
            return redirect
    return render(request, 'sectors/sector_detail.html', {
        'sector_page': page,
        'services_list': page.services.filter(is_active=True),
        'related_projects': page.related_projects(),
        'faqs': list(page.faqs.all()),
        'is_preview': preview,
        'noindex': preview,
        'no_alternates': preview,
        'page_identifier': 'sector_detail',
    })
