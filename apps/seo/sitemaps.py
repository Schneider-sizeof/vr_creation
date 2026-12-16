"""
Django Sitemaps for VR Creation Company.
Includes all content types with full multilingual support (French, English, Arabic)
and hreflang alternate links for Google Search Console.
"""
from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.seo.i18n import HREFLANG_MAP

from apps.services.models import Service
from apps.portfolio.models import Project, CaseStudy
from apps.blog.models import Article
from apps.core.models import Promotion
from apps.sectors.models import SectorPage


class BaseVRSitemap(Sitemap):
    """Base sitemap with HTTPS, strict canonical domain and multilingual hreflang enabled."""
    protocol = 'https'
    i18n = True
    alternates = True
    x_default = True  # x-default -> French version (LANGUAGE_CODE)

    def get_domain(self, site=None):
        return 'vrcreationcompany.com'

    def _urls(self, page, protocol, domain):
        """Align the sitemap alternates with the <link rel="alternate"> tags of
        the pages: same hreflang codes (fr-MA / en / ar-MA) and an x-default that
        points to the French URL. Django's default x-default strips the language
        prefix, which here is only a redirect (prefix_default_language=True)."""
        urls = super()._urls(page, protocol, domain)
        for url in urls:
            alternates = url.get('alternates') or []
            by_lang = {a['lang_code']: a['location'] for a in alternates if a['lang_code'] != 'x-default'}
            for alt in alternates:
                if alt['lang_code'] == 'x-default':
                    alt['location'] = by_lang.get(settings.LANGUAGE_CODE) or next(iter(by_lang.values()), alt['location'])
                else:
                    alt['lang_code'] = HREFLANG_MAP.get(alt['lang_code'], alt['lang_code'])
        return urls


class StaticViewSitemap(BaseVRSitemap):
    """Main static pages sitemap."""
    priority = 0.9
    changefreq = 'weekly'

    def items(self):
        from apps.seo.models import PageSEO
        noindex_ids = set(PageSEO.objects.filter(no_index=True).values_list('page_identifier', flat=True))
        return [name for name, page_id in self.PAGES if page_id not in noindex_ids]

    PAGES = [
        ('core:home', 'home'),
        ('core:about', 'about'),
        ('services:list', 'services'),
        ('services:city_hub', 'city_hub'),
        ('portfolio:project_list', 'portfolio'),
        ('portfolio:casestudy_list', 'case_studies'),
        ('portfolio:virtual_tours', 'virtual_tours'),
        ('sectors:list', 'sectors'),
        ('blog:list', 'blog'),
        ('contact:contact', 'contact'),
        ('core:promotions', 'promotions'),
        ('core:html_sitemap', 'sitemap'),
    ]

    def location(self, item):
        return reverse(item)

    def get_languages_for_item(self, item):
        langs = super().get_languages_for_item(item)
        if item == 'sectors:list':
            pages = list(SectorPage.objects.filter(status=SectorPage.STATUS_PUBLISHED))
            return [lang for lang in langs if any(p.is_available_in(lang) for p in pages)]
        return langs


class LegalViewSitemap(BaseVRSitemap):
    """Legal & compliance pages sitemap — dynamically excludes any page marked no_index."""
    priority = 0.3
    changefreq = 'yearly'

    PAGES = [('core:legal_notices', 'legal'), ('core:privacy_policy', 'privacy'), ('core:cookie_policy', 'cookies')]

    def items(self):
        # Only indexable URLs belong in the sitemap: skip pages set to
        # noindex in PageSEO (the legal pages are noindex by default).
        from apps.seo.models import PageSEO
        hidden = set(PageSEO.objects.filter(no_index=True).values_list('page_identifier', flat=True))
        return [name for name, ident in self.PAGES if ident not in hidden]

    def location(self, item):
        return reverse(item)


class ServiceSitemap(BaseVRSitemap):
    """Services sitemap."""
    changefreq = 'weekly'
    priority = 0.85

    def items(self):
        return Service.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at


class ProjectSitemap(BaseVRSitemap):
    """Portfolio projects sitemap."""
    changefreq = 'monthly'
    priority = 0.7

    def items(self):
        return Project.objects.all()

    def lastmod(self, obj):
        return obj.updated_at


class CaseStudySitemap(BaseVRSitemap):
    """Case studies sitemap."""
    changefreq = 'monthly'
    priority = 0.7

    def items(self):
        return CaseStudy.objects.all()

    def lastmod(self, obj):
        return obj.updated_at


class ArticleSitemap(BaseVRSitemap):
    """Blog articles sitemap."""
    changefreq = 'weekly'
    priority = 0.8

    def items(self):
        from django.utils import timezone
        return Article.objects.filter(
            is_published=True,
            published_date__lte=timezone.now()
        )

    def lastmod(self, obj):
        return obj.updated_at

    def get_languages_for_item(self, item):
        # Only languages the article is actually written in (no FR fallback).
        return [lang for lang in super().get_languages_for_item(item) if item.is_available_in(lang)]


class PromotionSitemap(BaseVRSitemap):
    """Promotion/pack pages sitemap."""
    changefreq = 'weekly'
    priority = 0.85

    def items(self):
        return Promotion.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at


class SectorPageSitemap(BaseVRSitemap):
    """Published sector landing pages — only the languages they are translated in."""
    changefreq = 'monthly'
    priority = 0.8

    def items(self):
        return SectorPage.objects.filter(status=SectorPage.STATUS_PUBLISHED)

    def get_languages_for_item(self, item):
        return [lang for lang in super().get_languages_for_item(item) if item.is_available_in(lang)]

    def lastmod(self, obj):
        return obj.updated_at


class CitySitemap(BaseVRSitemap):
    """City / Service areas landing pages sitemap."""
    changefreq = 'weekly'
    priority = 0.85

    def items(self):
        from apps.services.models import City
        return City.objects.filter(is_published=True).order_by('order')

    def lastmod(self, obj):
        return obj.updated_at


VR_SITEMAPS = {
    'static': StaticViewSitemap,
    'services': ServiceSitemap,
    'cities': CitySitemap,
    'projects': ProjectSitemap,
    'case_studies': CaseStudySitemap,
    'articles': ArticleSitemap,
    'promotions': PromotionSitemap,
    'sectors': SectorPageSitemap,
    'legal': LegalViewSitemap,
}
