from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.core'
    verbose_name = 'Site — Général'

    def ready(self):
        from .signals import connect_image_signals
        connect_image_signals()
