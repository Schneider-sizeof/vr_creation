"""
Generate responsive WebP variants for every image already stored in MEDIA_ROOT
and referenced by the database, and report heavy files.

    python manage.py optimize_media            # generate missing variants
    python manage.py optimize_media --force    # regenerate everything
    python manage.py optimize_media --report   # only list files > 300 KB

Originals are never modified or deleted.
"""
import os

from django.apps import apps as django_apps
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import models

from apps.core.images import generate_variants, get_manifest


class Command(BaseCommand):
    help = 'Generate WebP responsive variants for all stored images (originals untouched).'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true')
        parser.add_argument('--report', action='store_true', help='Only report heavy media files.')
        parser.add_argument('--threshold-kb', type=int, default=300)

    def handle(self, *args, **opts):
        if opts['report']:
            return self.report(opts['threshold_kb'])
        done = skipped = failed = 0
        seen = set()
        for model in django_apps.get_models():
            if not model.__module__.startswith('apps.'):
                continue
            fields = [f for f in model._meta.get_fields() if isinstance(f, models.ImageField)]
            if not fields:
                continue
            for obj in model.objects.all().iterator():
                for field in fields:
                    file = getattr(obj, field.attname)
                    name = getattr(file, 'name', '')
                    if not name or name in seen:
                        continue
                    seen.add(name)
                    if not file.storage.exists(name):
                        self.stdout.write(self.style.WARNING(f'  missing file: {name} ({model.__name__}#{obj.pk})'))
                        failed += 1
                        continue
                    if get_manifest(name) and not opts['force']:
                        skipped += 1
                        continue
                    manifest = generate_variants(name, storage=file.storage, force=opts['force'])
                    if manifest:
                        done += 1
                        self.stdout.write(f'  ok {name} -> {manifest["v"]}')
                    else:
                        failed += 1
        # Images referenced by raw URL (e.g. 360° panoramas in Project.virtual_tour_url)
        self.stdout.write(self.style.SUCCESS(f'Variants generated: {done}, already ok: {skipped}, problems: {failed}'))

    def report(self, threshold_kb):
        root = settings.MEDIA_ROOT
        rows = []
        for dirpath, _dirs, files in os.walk(root):
            if '/_opt' in dirpath.replace('\\', '/'):
                continue
            for f in files:
                path = os.path.join(dirpath, f)
                size = os.path.getsize(path)
                if size >= threshold_kb * 1024:
                    rows.append((size, os.path.relpath(path, root)))
        for size, rel in sorted(rows, reverse=True):
            self.stdout.write(f'{size / 1024 / 1024:8.2f} MiB  {rel}')
        self.stdout.write(self.style.SUCCESS(f'{len(rows)} file(s) above {threshold_kb} KB'))
