"""
Sector landing pages ("Secteurs") — one page per target industry
(promoteurs immobiliers, architectes, hôtels & tourisme...).

Pages are created as drafts. A language version is public only when the page
is published AND its title + value proposition are filled in that language
(see `is_available_in`), so an untranslated version is never exposed
(no French content under /ar/, no hreflang to a missing page).
"""
from django.db import models
from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext_lazy as _

CONTACT_SECTOR_CHOICES = [
    ('immobilier', _('Immobilier')),
    ('retail', _('Retail / Commerce')),
    ('architecture', _('Architecture')),
    ('tourisme', _('Tourisme')),
    ('evenementiel', _('Événementiel')),
    ('autre', _('Autre')),
]


class SectorPage(models.Model):
    STATUS_DRAFT = 'draft'
    STATUS_PUBLISHED = 'published'
    STATUS_CHOICES = [(STATUS_DRAFT, _('Brouillon')), (STATUS_PUBLISHED, _('Publié'))]

    title = models.CharField(_('Titre (H1)'), max_length=200)
    slug = models.SlugField(_('Slug'), max_length=200, unique=True)
    status = models.CharField(_('Statut'), max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT,
                              help_text=_('Seules les pages publiées sont visibles et présentes dans le sitemap.'))
    icon = models.CharField(_('Icône'), max_length=100, blank=True, default='fas fa-building',
                            help_text=_('Classe Font Awesome, ex : fas fa-hotel'))
    order = models.PositiveIntegerField(_('Ordre'), default=0)

    value_proposition = models.TextField(
        _('Proposition de valeur'), blank=True,
        help_text=_("Paragraphe d'introduction spécifique au secteur.")
    )
    challenges = models.TextField(
        _('Problèmes rencontrés par les clients'), blank=True,
        help_text=_('Un élément par ligne.')
    )
    benefits = models.TextField(_('Bénéfices commerciaux'), blank=True, help_text=_('Un élément par ligne.'))
    deliverables = models.TextField(_('Livrables disponibles'), blank=True, help_text=_('Un élément par ligne.'))
    body = models.TextField(_('Contenu complémentaire (HTML)'), blank=True)

    services = models.ManyToManyField('services.Service', blank=True, related_name='sector_pages',
                                      verbose_name=_('Services adaptés'))
    projects = models.ManyToManyField('portfolio.Project', blank=True, related_name='sector_pages',
                                      verbose_name=_('Réalisations liées'),
                                      help_text=_('Uniquement des réalisations réelles et pertinentes.'))
    portfolio_sector = models.ForeignKey('portfolio.Sector', on_delete=models.SET_NULL, null=True, blank=True,
                                         related_name='sector_pages', verbose_name=_('Secteur du portfolio'),
                                         help_text=_('Ajoute automatiquement les réalisations de ce secteur.'))
    contact_sector = models.CharField(_('Secteur pré-rempli dans le formulaire'), max_length=50,
                                      choices=CONTACT_SECTOR_CHOICES, blank=True)
    featured_image = models.ImageField(_('Image principale'), upload_to='sectors/', blank=True, null=True)

    meta_title = models.CharField(_('Titre SEO'), max_length=70, blank=True)
    meta_description = models.CharField(_('Description SEO'), max_length=160, blank=True)

    created_at = models.DateTimeField(_('Créé le'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Modifié le'), auto_now=True)

    class Meta:
        verbose_name = _('Page secteur')
        verbose_name_plural = _('Pages secteurs')
        ordering = ['order', 'title']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        from django.core.cache import cache
        cache.delete_many([f'sectors_url:{l}' for l in ('fr', 'en', 'ar')])

    def get_absolute_url(self):
        return reverse('sectors:detail', kwargs={'slug': self.slug})

    @property
    def is_published(self):
        return self.status == self.STATUS_PUBLISHED

    def is_available_in(self, lang):
        """Published and translated (title + value proposition) in `lang`."""
        if not self.is_published:
            return False
        return bool(getattr(self, f'title_{lang}', None)) and bool(getattr(self, f'value_proposition_{lang}', None))

    def is_available(self):
        return self.is_available_in(translation.get_language() or 'fr')

    @staticmethod
    def _lines(text):
        return [line.strip(' -•\t') for line in (text or '').splitlines() if line.strip(' -•\t')]

    @property
    def challenge_list(self):
        return self._lines(self.challenges)

    @property
    def benefit_list(self):
        return self._lines(self.benefits)

    @property
    def deliverable_list(self):
        return self._lines(self.deliverables)

    def related_projects(self, limit=6):
        from apps.portfolio.models import Project
        ids = set(self.projects.values_list('pk', flat=True))
        if self.portfolio_sector_id:
            ids |= set(Project.objects.filter(sector_id=self.portfolio_sector_id).values_list('pk', flat=True))
        return Project.objects.filter(pk__in=ids).select_related('sector')[:limit]


class SectorFAQ(models.Model):
    page = models.ForeignKey(SectorPage, on_delete=models.CASCADE, related_name='faqs', verbose_name=_('Page'))
    question = models.CharField(_('Question'), max_length=300)
    answer = models.TextField(_('Réponse'))
    order = models.PositiveIntegerField(_('Ordre'), default=0)

    class Meta:
        verbose_name = _('Question fréquente')
        verbose_name_plural = _('Questions fréquentes')
        ordering = ['order', 'pk']

    def __str__(self):
        return self.question
