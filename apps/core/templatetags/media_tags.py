"""
Template tags for responsive, optimised images.

    {% load media_tags %}
    {% responsive_image service.featured_image alt=service.title css="w-full h-full object-cover" sizes="(min-width:1024px) 33vw, 100vw" %}
    {% responsive_image site_settings.hero_video_poster alt="..." loading="eager" fetchpriority="high" sizes="100vw" %}
    {% image_preload site_settings.hero_video_poster sizes="100vw" %}
    {{ item.image|image_variant:1920 }}   -> URL of the largest variant <= 1920 (or original)

Falls back to the original file when variants have not been generated yet.
"""
from django import template
from django.utils.html import format_html, format_html_join
from django.utils.safestring import mark_safe

from apps.core.images import build_sources, get_manifest, variant_name

register = template.Library()


def _name_and_url(image):
    """Accept a FieldFile, a plain URL string, or None."""
    if not image:
        return None, ''
    if isinstance(image, str):
        return None, image
    name = getattr(image, 'name', '') or ''
    try:
        url = image.url
    except Exception:
        url = ''
    return name, url


def _static_dimensions(url):
    """(w, h) of a /static/ image (read once, cached) to avoid layout shift."""
    from django.conf import settings
    from django.core.cache import cache
    static_url = settings.STATIC_URL or '/static/'
    if not url.startswith(static_url):
        return None
    key = f'static_dims:{url}'
    dims = cache.get(key)
    if dims is None:
        dims = ()
        try:
            from django.contrib.staticfiles import finders
            from PIL import Image
            path = finders.find(url[len(static_url):])
            if path:
                with Image.open(path) as im:
                    dims = im.size
        except Exception:
            dims = ()
        cache.set(key, dims, 60 * 60 * 24)
    return dims or None


@register.simple_tag
def responsive_image(image, alt='', css='', sizes='100vw', loading='lazy', fetchpriority='',
                     width=None, height=None, extra='', img_id='', fallback=''):
    name, url = _name_and_url(image)
    if not url:
        url = fallback
    if not url:
        return ''
    sources = build_sources(name) if name else None
    attrs = [('alt', alt or '')]
    if css:
        attrs.append(('class', css))
    if img_id:
        attrs.append(('id', img_id))
    if sources:
        attrs.append(('src', sources['src']))
        attrs.append(('srcset', sources['srcset']))
        attrs.append(('sizes', sizes))
        width = width or sources['width']
        height = height or sources['height']
    else:
        attrs.append(('src', url))
        if not (width and height):
            dims = _static_dimensions(url)
            if dims:
                width, height = dims
    if width and height:
        attrs.append(('width', str(width)))
        attrs.append(('height', str(height)))
    if loading:
        attrs.append(('loading', loading))
    if fetchpriority:
        attrs.append(('fetchpriority', fetchpriority))
    attrs.append(('decoding', 'async' if loading == 'lazy' else 'auto'))
    rendered = format_html_join(' ', '{}="{}"', attrs)
    return format_html('<img {} {}>', rendered, mark_safe(extra))


@register.simple_tag
def image_preload(image, sizes='100vw'):
    """<link rel=preload> for an LCP image (uses imagesrcset when variants exist)."""
    name, url = _name_and_url(image)
    if not url:
        return ''
    sources = build_sources(name) if name else None
    if sources:
        return format_html(
            '<link rel="preload" as="image" href="{}" imagesrcset="{}" imagesizes="{}" fetchpriority="high">',
            sources['src'], sources['srcset'], sizes,
        )
    return format_html('<link rel="preload" as="image" href="{}" fetchpriority="high">', url)


@register.filter
def image_variant(image, max_width=1920):
    """URL of the largest WebP variant not wider than max_width, else the original URL."""
    name, url = _name_and_url(image)
    if not name:
        return url
    manifest = get_manifest(name)
    if not manifest or not manifest.get('v'):
        return url
    try:
        max_width = int(max_width)
    except (TypeError, ValueError):
        max_width = 1920
    candidates = [w for w in manifest['v'] if w <= max_width] or [min(manifest['v'])]
    from django.core.files.storage import default_storage
    return default_storage.url(variant_name(name, max(candidates)))
