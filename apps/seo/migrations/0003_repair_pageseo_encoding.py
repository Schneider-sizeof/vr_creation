"""
The former seed_seo command file was saved double-encoded, so PageSEO titles,
descriptions and keywords were stored as mojibake ('ModÃ©lisation', 'Ù†Ù…...')
and shown as-is in <title> and meta description. Repair them in place
(only values that decode cleanly are changed).
"""
from django.db import migrations

FIELDS = [f'{base}{suffix}' for base in ('meta_title', 'meta_description', 'keywords')
          for suffix in ('', '_fr', '_en', '_ar')]


def repair(apps, schema_editor):
    from apps.seo.text_repair import repair_mojibake
    PageSEO = apps.get_model('seo', 'PageSEO')
    for page in PageSEO.objects.all():
        changed = {}
        for field in FIELDS:
            if not hasattr(page, field):
                continue
            old = getattr(page, field)
            new = repair_mojibake(old)
            if new != old:
                changed[field] = new
        if changed:
            PageSEO.objects.filter(pk=page.pk).update(**changed)


class Migration(migrations.Migration):
    dependencies = [('seo', '0002_pageseo_keywords_pageseo_keywords_ar_and_more')]
    operations = [migrations.RunPython(repair, migrations.RunPython.noop)]
