"""
Language-aware URL helpers.

Detail pages use translated slugs (django-modeltranslation: slug_fr / slug_en /
slug_ar). Swapping the /fr/ prefix of the current URL (django's translate_url)
therefore produces wrong alternates, e.g. /ar/realisations/villa-mediterranee/
instead of /ar/realisations/fyl-lbhr-labyd-lmtost-km-khs-fkhr/.

These helpers build URLs from the translated *objects* instead.
"""
import re

from django.conf import settings
from django.http import HttpResponsePermanentRedirect
from django.urls import Resolver404, resolve, translate_url
from django.utils import translation

LANG_CODES = [code for code, _name in settings.LANGUAGES]
HREFLANG_MAP = {'fr': 'fr-MA', 'en': 'en', 'ar': 'ar-MA'}
SEO_OBJECT_KEYS = ('seo_object', 'service', 'project', 'article', 'case_study', 'promotion', 'sector_page', 'city')


def object_url(obj, lang):
    """Absolute path of `obj` in language `lang` (uses the slug translated for that language)."""
    with translation.override(lang):
        return obj.get_absolute_url()


def object_alternates(obj):
    return {lang: object_url(obj, lang) for lang in LANG_CODES if is_available_in(obj, lang)}


def is_available_in(obj, lang):
    """Objects may opt out of a language (e.g. a sector page not yet translated)."""
    checker = getattr(obj, 'is_available_in', None)
    return checker(lang) if callable(checker) else True


def seo_object_from_context(context):
    for key in SEO_OBJECT_KEYS:
        obj = context.get(key)
        if obj is not None and hasattr(obj, 'get_absolute_url') and not isinstance(obj, (dict, str)):
            return obj
    return None


def page_alternates(context):
    """
    {lang: path} for the page being rendered, or {} when no alternates apply
    (error pages, noindex pages...).
    """
    if context.get('no_alternates'):
        return {}
    request = context.get('request')
    if request is None:
        return {}
    obj = seo_object_from_context(context)
    if obj is not None:
        return object_alternates(obj)
    current = translation.get_language() or settings.LANGUAGE_CODE
    out = {}
    for lang in LANG_CODES:
        with translation.override(current):
            out[lang] = translate_url(request.path, lang)
    return out


def canonical_redirect(request, obj):
    """
    301 to the canonical URL of `obj` in the active language when the requested
    path differs (e.g. Arabic slug requested under /fr/). Returns None if OK.
    """
    expected = obj.get_absolute_url()
    if request.path != expected:
        query = request.META.get('QUERY_STRING', '')
        return HttpResponsePermanentRedirect(expected + (('?' + query) if query else ''))
    return None


# ---------------------------------------------------------------------------
# Internal links inside rich text stored in the database
# ---------------------------------------------------------------------------
_HREF_RE = re.compile(r'href="(/(fr|en|ar)/[^"#?]*)([^"]*)"')


def _lookup_detail_object(match):
    """Return the model instance targeted by a resolved detail URL, or None."""
    from django.db.models import Q
    slug = match.kwargs.get('slug')
    if not slug:
        return None
    by_slug = Q(slug_fr=slug) | Q(slug_en=slug) | Q(slug_ar=slug)
    name = f'{match.namespace}:{match.url_name}' if match.namespace else match.url_name
    try:
        if name == 'services:detail':
            from apps.services.models import Service
            return Service.objects.filter(by_slug).first()
        if name == 'portfolio:project_detail':
            from apps.portfolio.models import Project
            return Project.objects.filter(by_slug).first()
        if name == 'portfolio:casestudy_detail':
            from apps.portfolio.models import CaseStudy, Project
            return CaseStudy.objects.filter(by_slug).first() or Project.objects.filter(by_slug).first()
        if name == 'blog:detail':
            from apps.blog.models import Article
            return Article.objects.filter(by_slug).first()
        if name == 'core:promotion_detail':
            from apps.core.models import Promotion
            return Promotion.objects.filter(slug=slug).first()
        if name == 'sectors:detail':
            from apps.sectors.models import SectorPage
            return SectorPage.objects.filter(by_slug).first()
    except Exception:
        return None
    return None


def localize_path(path, target_lang):
    """
    Rewrite an internal path written for one language (/fr/...) to the
    equivalent path in `target_lang`, resolving translated slugs. Unknown
    paths are returned unchanged.
    """
    m = re.match(r'^/(fr|en|ar)/', path)
    if not m:
        return path
    src_lang = m.group(1)
    try:
        with translation.override(src_lang):
            match = resolve(path)
    except Resolver404:
        return path
    obj = _lookup_detail_object(match)
    if obj is not None:
        return object_url(obj, target_lang)
    if src_lang == target_lang:
        return path
    with translation.override(src_lang):
        return translate_url(path, target_lang)


def localize_links(html, target_lang=None):
    """Rewrite every internal href="/xx/..." in `html` for the target language."""
    if not html or 'href="/' not in html:
        return html
    target_lang = target_lang or translation.get_language() or settings.LANGUAGE_CODE
    cache = {}

    def repl(m):
        path, rest = m.group(1), m.group(3)
        if path not in cache:
            cache[path] = localize_path(path, target_lang)
        return f'href="{cache[path]}{rest}"'

    return _HREF_RE.sub(repl, html)
