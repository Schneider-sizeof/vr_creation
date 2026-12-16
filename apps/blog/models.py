"""
Blog models — Articles and Categories.
"""
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class Category(models.Model):
    """Blog article category."""
    name = models.CharField(_('Nom'), max_length=200)
    slug = models.SlugField(_('Slug'), max_length=200, unique=True)
    description = models.TextField(_('Description'), blank=True)

    class Meta:
        verbose_name = _('Catégorie')
        verbose_name_plural = _('Catégories')
        ordering = ['name']

    def __str__(self):
        return self.name


class Author(models.Model):
    """Author profile shown under articles and in BlogPosting structured data.
    Only real people (or the company itself) with a validated bio."""
    name = models.CharField(_('Nom'), max_length=200)
    slug = models.SlugField(_('Slug'), max_length=200, unique=True)
    job_title = models.CharField(_('Fonction'), max_length=200, blank=True)
    bio = models.TextField(_('Biographie'), blank=True)
    photo = models.ImageField(_('Photo'), upload_to='blog/authors/', blank=True, null=True)
    profile_url = models.URLField(_('Profil public (LinkedIn, site…)'), blank=True)
    is_active = models.BooleanField(_('Actif'), default=True)

    class Meta:
        verbose_name = _('Auteur')
        verbose_name_plural = _('Auteurs')
        ordering = ['name']

    def __str__(self):
        return self.name


class Article(models.Model):
    """Blog article / actualité."""

    STATUS_CHOICES = [
        ('draft', _('Brouillon')),
        ('published', _('Publié')),
    ]

    title = models.CharField(_('Titre'), max_length=300)
    slug = models.SlugField(_('Slug'), max_length=300, unique=True)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='articles', verbose_name=_('Catégorie')
    )
    author = models.CharField(_('Auteur'), max_length=200, default='VR Creation')
    author_profile = models.ForeignKey(
        Author, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='articles', verbose_name=_('Fiche auteur'),
        help_text=_('Optionnel : remplace le champ texte « Auteur » et affiche la biographie.'),
    )
    related_services = models.ManyToManyField(
        'services.Service', blank=True, related_name='articles',
        verbose_name=_('Services liés'),
        help_text=_('Affichés en fin d\'article (maillage interne vers les pages services).'),
    )
    excerpt = models.TextField(
        _('Extrait'), max_length=500,
        help_text=_('Résumé de l\'article (max 500 caractères)')
    )
    content = models.TextField(_('Contenu'))
    meta_title = models.CharField(
        _('Titre SEO'), max_length=70, blank=True,
        help_text=_('Titre pour les moteurs de recherche (max 70 caractères). Laisser vide pour utiliser le titre de l\'article.')
    )
    meta_description = models.CharField(
        _('Description SEO'), max_length=160, blank=True,
        help_text=_('Description pour les moteurs de recherche (max 160 caractères). Laisser vide pour utiliser l\'extrait.')
    )
    featured_image = models.ImageField(
        _('Image principale'), upload_to='blog/', blank=True, null=True
    )
    published_date = models.DateTimeField(_('Date de publication'))
    status = models.CharField(
        _('Statut'), max_length=20, choices=STATUS_CHOICES, default='draft'
    )
    is_published = models.BooleanField(_('Publié'), default=False)
    ai_generated = models.BooleanField(_('Généré par IA'), default=False)
    reading_time = models.PositiveIntegerField(
        _('Temps de lecture (min)'), default=5,
        help_text=_('Calculé automatiquement à l\'enregistrement (≈ 200 mots/min).'),
    )
    word_count = models.PositiveIntegerField(_('Nombre de mots'), default=0, editable=False)
    created_at = models.DateTimeField(_('Créé le'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Modifié le'), auto_now=True)

    class Meta:
        verbose_name = _('Article')
        verbose_name_plural = _('Articles')
        ordering = ['-published_date']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        # Synchronize status and is_published
        if self.status == 'published':
            self.is_published = True
        elif self.status == 'draft':
            self.is_published = False
        elif self.is_published:
            self.status = 'published'
        else:
            self.status = 'draft'

        # Reading time is always derived from the (French) body so that it
        # stays right after edits (the former logic froze it after 1st save).
        from .rendering import reading_minutes, word_count
        self.word_count = word_count(getattr(self, 'content_fr', None) or self.content)
        self.reading_time = reading_minutes(self.word_count)

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('blog:detail', kwargs={'slug': self.slug})

    def is_available_in(self, lang):
        """Published and actually written in `lang` (no French fallback)."""
        return bool(self.is_published and getattr(self, f'title_{lang}', None)
                    and getattr(self, f'content_{lang}', None))

    def get_related(self, limit=3):
        """Same category first, then the most recent published articles."""
        from django.utils import timezone
        base = Article.objects.filter(is_published=True, published_date__lte=timezone.now()).exclude(pk=self.pk)
        related = list(base.filter(category=self.category)[:limit]) if self.category_id else []
        if len(related) < limit:
            related += list(base.exclude(pk__in=[a.pk for a in related])[:limit - len(related)])
        return related
