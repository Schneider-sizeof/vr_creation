"""
Fix internal links stored in service descriptions: /xx/etudes-de-cas/<slug>/
pointed to portfolio projects (Résidence Azure, Villa Méditerranée, Concept
Store Lumière) that live under /xx/realisations/<slug>/ — they returned 404.

Only slugs that are NOT real case studies are rewritten. Reverse is a no-op
(the old links were broken). A runtime 301 also exists in portfolio.views.
"""
import re

from django.db import migrations

TEXT_FIELDS = [
    f'{base}_{lang}' for base in ('full_description', 'short_description')
    for lang in ('fr', 'en', 'ar')
] + ['full_description', 'short_description']

LINK_RE = re.compile(r'/(fr|en|ar)/etudes-de-cas/([a-z0-9-]+)/')


def fix_links(apps, schema_editor):
    Service = apps.get_model('services', 'Service')
    CaseStudy = apps.get_model('portfolio', 'CaseStudy')
    case_slugs = set()
    for cs in CaseStudy.objects.all():
        for f in ('slug', 'slug_fr', 'slug_en', 'slug_ar'):
            v = getattr(cs, f, None)
            if v:
                case_slugs.add(v)

    def repl(m):
        if m.group(2) in case_slugs:
            return m.group(0)
        return f'/{m.group(1)}/realisations/{m.group(2)}/'

    for svc in Service.objects.all():
        changed = []
        for field in TEXT_FIELDS:
            if not hasattr(svc, field):
                continue
            value = getattr(svc, field) or ''
            new = LINK_RE.sub(repl, value)
            if new != value:
                setattr(svc, field, new)
                changed.append(field)
        if changed:
            svc.save(update_fields=sorted(set(changed)))


class Migration(migrations.Migration):
    dependencies = [
        ('services', '0004_sync_service_slug_translations'),
        ('portfolio', '0001_initial'),
    ]
    operations = [migrations.RunPython(fix_links, migrations.RunPython.noop)]
