"""
Root URL configuration for VR Creation Company.
Multilingual URL patterns with i18n_patterns.
"""
from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path, re_path
from django.views.generic import RedirectView

from apps.core.media_views import serve_media
from apps.seo.sitemaps import VR_SITEMAPS
from apps.seo.views import robots_txt

# Non-i18n URLs
urlpatterns = [
    path('favicon.ico', RedirectView.as_view(url=settings.STATIC_URL + 'img/favicon.ico', permanent=True)),
    path('vrcreation_dashboard/', RedirectView.as_view(url='/fr/vrcreation_dashboard/', permanent=False)),
    path('vrcreation_dashboard', RedirectView.as_view(url='/fr/vrcreation_dashboard/', permanent=False)),
    path('sitemap.xml', sitemap, {'sitemaps': VR_SITEMAPS},
         name='django.contrib.sitemaps.views.sitemap'),
    path('robots.txt', robots_txt, name='robots_txt'),
    path('i18n/', include('django.conf.urls.i18n')),

    # 301 Permanent redirects for legacy non-prefixed paths to French defaults
    path('contact/', RedirectView.as_view(url='/fr/contact/', permanent=True)),
    path('contact', RedirectView.as_view(url='/fr/contact/', permanent=True)),
    path('about/', RedirectView.as_view(url='/fr/a-propos/', permanent=True)),
    path('about', RedirectView.as_view(url='/fr/a-propos/', permanent=True)),
    path('a-propos/', RedirectView.as_view(url='/fr/a-propos/', permanent=True)),
    path('a-propos', RedirectView.as_view(url='/fr/a-propos/', permanent=True)),
    path('services/', RedirectView.as_view(url='/fr/services/', permanent=True)),
    path('services', RedirectView.as_view(url='/fr/services/', permanent=True)),
    path('portfolio/', RedirectView.as_view(url='/fr/realisations/', permanent=True)),
    path('portfolio', RedirectView.as_view(url='/fr/realisations/', permanent=True)),
    path('realisations/', RedirectView.as_view(url='/fr/realisations/', permanent=True)),
    path('realisations', RedirectView.as_view(url='/fr/realisations/', permanent=True)),
    path('blog/', RedirectView.as_view(url='/fr/blog/', permanent=True)),
    path('blog', RedirectView.as_view(url='/fr/blog/', permanent=True)),
    path('promotions/', RedirectView.as_view(url='/fr/promotions/', permanent=True)),
    path('promotions', RedirectView.as_view(url='/fr/promotions/', permanent=True)),
    path('plan-du-site/', RedirectView.as_view(url='/fr/plan-du-site/', permanent=True)),
    path('plan-du-site', RedirectView.as_view(url='/fr/plan-du-site/', permanent=True)),
    path('zones-intervention/', RedirectView.as_view(url='/fr/zones-intervention/', permanent=True)),
    path('zones-intervention', RedirectView.as_view(url='/fr/zones-intervention/', permanent=True)),
    path('service-areas/', RedirectView.as_view(url='/en/zones-intervention/', permanent=True)),
    path('service-areas', RedirectView.as_view(url='/en/zones-intervention/', permanent=True)),
    re_path(r'^(?:مناطق-الخدمة|%D9%85%D9%86%D8%A7%D8%B7%D9%82-%D8%A7%D9%84%D8%AE%D8%AF%D9%85%D8%A9)/?$', RedirectView.as_view(url='/ar/zones-intervention/', permanent=True)),
    path('contact/', RedirectView.as_view(url='/fr/contact/', permanent=True)),
    path('contact', RedirectView.as_view(url='/fr/contact/', permanent=True)),
    path('visites-virtuelles/', RedirectView.as_view(url='/fr/visites-virtuelles/', permanent=True)),
    path('visites-virtuelles', RedirectView.as_view(url='/fr/visites-virtuelles/', permanent=True)),
    path('etudes-de-cas/', RedirectView.as_view(url='/fr/etudes-de-cas/', permanent=True)),
    path('etudes-de-cas', RedirectView.as_view(url='/fr/etudes-de-cas/', permanent=True)),
    path('mentions-legales/', RedirectView.as_view(url='/fr/mentions-legales/', permanent=True)),
    path('mentions-legales', RedirectView.as_view(url='/fr/mentions-legales/', permanent=True)),
    path('confidentialite/', RedirectView.as_view(url='/fr/confidentialite/', permanent=True)),
    path('confidentialite', RedirectView.as_view(url='/fr/confidentialite/', permanent=True)),
    path('cookies/', RedirectView.as_view(url='/fr/cookies/', permanent=True)),
    path('cookies', RedirectView.as_view(url='/fr/cookies/', permanent=True)),
    path('offres/', RedirectView.as_view(url='/fr/promotions/', permanent=True)),
    path('offres', RedirectView.as_view(url='/fr/promotions/', permanent=True)),
    path('offres-speciales/', RedirectView.as_view(url='/fr/promotions/', permanent=True)),
    path('offres-speciales', RedirectView.as_view(url='/fr/promotions/', permanent=True)),
]

# i18n URL patterns (prefixed by /fr/, /en/, /ar/)
urlpatterns += i18n_patterns(
    path('vrcreation_dashboard/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('', include('apps.services.urls')),
    path('', include('apps.portfolio.urls')),
    path('', include('apps.blog.urls')),
    path('', include('apps.sectors.urls')),
    path('', include('apps.contact.urls')),
    prefix_default_language=True,
)

# Always serve media files (user uploads) — Django's static() helper returns [] when DEBUG=False.
# serve_media adds Cache-Control + HTTP Range support (needed for MP4 playback on Safari/iOS).
urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve_media, {'document_root': settings.MEDIA_ROOT}),
]

# Serve static files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Custom error handlers
handler404 = 'apps.core.views.custom_404'
handler500 = 'apps.core.views.custom_500'

# Admin site customization
admin.site.site_header = 'VR Creation — Administration'
admin.site.site_title = 'VR Creation Admin'
admin.site.index_title = 'Tableau de bord'
