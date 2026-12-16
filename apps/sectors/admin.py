from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from modeltranslation.admin import TabbedTranslationAdmin, TranslationTabularInline

from .models import SectorFAQ, SectorPage


class SectorFAQInline(TranslationTabularInline):
    model = SectorFAQ
    extra = 0
    fields = ('question', 'answer', 'order')


@admin.register(SectorPage)
class SectorPageAdmin(TabbedTranslationAdmin):
    list_display = ('title', 'slug', 'status', 'languages_ready', 'order', 'updated_at')
    list_editable = ('status', 'order')
    list_filter = ('status',)
    search_fields = ('title', 'value_proposition')
    filter_horizontal = ('services', 'projects')
    inlines = [SectorFAQInline]
    fieldsets = (
        (None, {'fields': ('title', 'slug', 'status', 'icon', 'order', 'featured_image')}),
        (_('Contenu'), {'fields': ('value_proposition', 'challenges', 'benefits', 'deliverables', 'body')}),
        (_('Maillage interne'), {'fields': ('services', 'projects', 'portfolio_sector', 'contact_sector')}),
        (_('Optimisation SEO'), {'classes': ('collapse',), 'fields': ('meta_title', 'meta_description')}),
    )

    @admin.display(description=_('Langues prêtes'))
    def languages_ready(self, obj):
        ready = [lang.upper() for lang in ('fr', 'en', 'ar')
                 if getattr(obj, f'title_{lang}', None) and getattr(obj, f'value_proposition_{lang}', None)]
        return ', '.join(ready) or '—'
