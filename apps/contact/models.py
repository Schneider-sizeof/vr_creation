"""
Contact models.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class ContactSubmission(models.Model):
    """Contact form submissions stored in database."""

    SECTOR_CHOICES = [
        ('immobilier', _('Immobilier')),
        ('retail', _('Retail / Commerce')),
        ('architecture', _('Architecture')),
        ('tourisme', _('Tourisme')),
        ('evenementiel', _('Événementiel')),
        ('autre', _('Autre')),
    ]

    name = models.CharField(_('Nom complet'), max_length=200)
    email = models.EmailField(_('Email'))
    phone = models.CharField(_('Téléphone'), max_length=30, blank=True)
    subject = models.CharField(_('Sujet'), max_length=300)
    sector = models.CharField(
        _('Secteur d\'activité'), max_length=50,
        choices=SECTOR_CHOICES, blank=True
    )
    message = models.TextField(_('Message'))
    created_at = models.DateTimeField(_('Envoyé le'), auto_now_add=True)
    is_read = models.BooleanField(_('Lu'), default=False)

    # --- Lead attribution (no tracking cookie required; filled from the URL,
    # the referring page and, only with analytics consent, the first page of
    # the visit kept in sessionStorage). All optional, never shown publicly.
    service_interest = models.CharField(_('Service demandé'), max_length=120, blank=True)
    sector_page = models.CharField(_('Page secteur d\'origine'), max_length=120, blank=True)
    language = models.CharField(_('Langue'), max_length=5, blank=True)
    source_page = models.CharField(_('Page d\'origine (CTA)'), max_length=500, blank=True)
    landing_page = models.CharField(_('Page d\'entrée de la visite'), max_length=500, blank=True)
    referrer = models.CharField(_('Référent externe'), max_length=500, blank=True)
    utm_source = models.CharField('utm_source', max_length=100, blank=True)
    utm_medium = models.CharField('utm_medium', max_length=100, blank=True)
    utm_campaign = models.CharField('utm_campaign', max_length=150, blank=True)
    utm_term = models.CharField('utm_term', max_length=150, blank=True)
    utm_content = models.CharField('utm_content', max_length=150, blank=True)

    ATTRIBUTION_FIELDS = (
        'service_interest', 'sector_page', 'source_page', 'landing_page', 'referrer',
        'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content',
    )

    @property
    def acquisition_channel(self):
        """Coarse channel for the admin list (no external call)."""
        if self.utm_medium:
            return f'{self.utm_source or "?"} / {self.utm_medium}'
        if self.utm_source:
            return self.utm_source
        ref = (self.referrer or '').lower()
        if not ref:
            return _('Direct / inconnu')
        for engine in ('google.', 'bing.', 'duckduckgo.', 'yahoo.', 'yandex.', 'ecosia.'):
            if engine in ref:
                return _('Recherche organique')
        for social in ('facebook.', 'instagram.', 'linkedin.', 'lnkd.in', 't.co', 'youtube.', 'tiktok.'):
            if social in ref:
                return _('Réseaux sociaux')
        return _('Site référent')

    class Meta:
        verbose_name = _('Message de contact')
        verbose_name_plural = _('Messages de contact')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} — {self.subject} ({self.created_at:%d/%m/%Y})"
