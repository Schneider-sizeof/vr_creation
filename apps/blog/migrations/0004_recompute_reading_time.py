"""Recompute word_count / reading_time of existing articles (the former save()
froze the value after the first save). Display-only data, reversible no-op."""
from django.db import migrations


def recompute(apps, schema_editor):
    from apps.blog.rendering import reading_minutes, word_count
    Article = apps.get_model('blog', 'Article')
    for article in Article.objects.all():
        words = word_count(article.content_fr or article.content)
        Article.objects.filter(pk=article.pk).update(word_count=words, reading_time=reading_minutes(words))


class Migration(migrations.Migration):
    dependencies = [('blog', '0003_authors_related_services_word_count')]
    operations = [migrations.RunPython(recompute, migrations.RunPython.noop)]
