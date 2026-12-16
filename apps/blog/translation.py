"""
Model translation for Blog app.
"""
from modeltranslation.translator import translator, TranslationOptions
from .models import Author, Category, Article


class CategoryTranslation(TranslationOptions):
    fields = ('name', 'slug', 'description')


class ArticleTranslation(TranslationOptions):
    fields = ('title', 'slug', 'author', 'excerpt', 'content', 'meta_title', 'meta_description')


class AuthorTranslation(TranslationOptions):
    fields = ('job_title', 'bio')


translator.register(Author, AuthorTranslation)
translator.register(Category, CategoryTranslation)
translator.register(Article, ArticleTranslation)
