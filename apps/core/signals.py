"""
Automatic optimisation of images uploaded from the admin.

Every model of the project apps (apps.*) that has an ImageField gets a
post_save hook generating responsive WebP variants (see apps/core/images.py).
Failures are logged and never block the save.
"""
import logging

from django.apps import apps as django_apps
from django.conf import settings
from django.db import models
from django.db.models.signals import post_save

from .images import generate_variants

logger = logging.getLogger(__name__)


def _image_fields(model):
    return [f for f in model._meta.get_fields() if isinstance(f, models.ImageField)]


def optimise_instance_images(sender, instance, raw=False, **kwargs):
    if raw or not getattr(settings, 'IMAGE_AUTO_OPTIMIZE', True):
        return
    for field in _image_fields(sender):
        file = getattr(instance, field.attname, None)
        name = getattr(file, 'name', '')
        if not name:
            continue
        try:
            generate_variants(name, storage=file.storage)
        except Exception:
            logger.exception('Image optimisation failed for %s.%s (%s)', sender.__name__, field.name, name)


def connect_image_signals():
    for model in django_apps.get_models():
        if not model.__module__.startswith('apps.'):
            continue
        if _image_fields(model):
            post_save.connect(
                optimise_instance_images, sender=model,
                dispatch_uid=f'optimise-images-{model._meta.label_lower}',
            )
