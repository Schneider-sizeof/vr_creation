"""
Migration 0002 added `status` with default 'draft' to articles that were
already public (is_published=True). Article.save() treats `status` as the
source of truth, so editing such an article in the admin silently
unpublished it. Align status on the CURRENT public visibility (no article
changes visibility here).
"""
from django.db import migrations


def sync(apps, schema_editor):
    Article = apps.get_model('blog', 'Article')
    Article.objects.filter(is_published=True).exclude(status='published').update(status='published')


class Migration(migrations.Migration):
    dependencies = [('blog', '0006_seed_draft_article_briefs')]
    operations = [migrations.RunPython(sync, migrations.RunPython.noop)]
