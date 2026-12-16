"""
Admin configuration for Contact app.
"""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import ContactSubmission


@admin.register(ContactSubmission)
class ContactSubmissionAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'sector', 'service_interest', 'channel', 'language', 'created_at', 'is_read')
    list_filter = ('is_read', 'sector', 'language', 'utm_source', 'utm_medium', 'created_at')
    list_editable = ('is_read',)
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('name', 'email', 'phone', 'subject', 'sector', 'message', 'created_at',
                       'language', 'channel') + ContactSubmission.ATTRIBUTION_FIELDS
    date_hierarchy = 'created_at'

    fieldsets = (
        (_('Expéditeur'), {
            'fields': ('name', 'email', 'phone', 'sector')
        }),
        (_('Message'), {
            'fields': ('subject', 'message')
        }),
        (_('Origine du lead'), {
            'fields': ('channel', 'language', 'service_interest', 'sector_page', 'source_page',
                       'landing_page', 'referrer', 'utm_source', 'utm_medium', 'utm_campaign',
                       'utm_term', 'utm_content'),
            'classes': ('collapse',),
        }),
        (_('Statut'), {
            'fields': ('is_read', 'created_at')
        }),
    )

    @admin.display(description=_('Canal'))
    def channel(self, obj):
        return obj.acquisition_channel

    def has_add_permission(self, request):
        return False  # Submissions come from the form only
