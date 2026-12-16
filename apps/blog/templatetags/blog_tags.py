from django import template
from django.utils.safestring import mark_safe

from apps.blog.rendering import render_markdown

register = template.Library()


@register.filter(name='markdown')
def markdown_filter(text):
    """Markdown/HTML → sanitized HTML (see apps.blog.rendering)."""
    return mark_safe(render_markdown(text))
