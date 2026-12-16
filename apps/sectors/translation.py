from modeltranslation.translator import TranslationOptions, translator

from .models import SectorFAQ, SectorPage


class SectorPageTranslation(TranslationOptions):
    fields = ('title', 'slug', 'value_proposition', 'challenges', 'benefits', 'deliverables', 'body',
              'meta_title', 'meta_description')


class SectorFAQTranslation(TranslationOptions):
    fields = ('question', 'answer')


translator.register(SectorPage, SectorPageTranslation)
translator.register(SectorFAQ, SectorFAQTranslation)
