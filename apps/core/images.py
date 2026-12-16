"""
Responsive image pipeline.

For every uploaded image (any ImageField of the project apps) we generate
WebP variants at several widths next to the original, inside an `_opt/`
sub-folder, plus a small JSON manifest:

    media/services/foo.jpg                 (original, never modified)
    media/services/_opt/foo-480.webp
    media/services/_opt/foo-800.webp
    media/services/_opt/foo-1200.webp
    media/services/_opt/foo-1920.webp
    media/services/_opt/foo.json           {"w": 4000, "h": 2250, "v": [480, 800, 1200, 1920]}

Templates use the `{% responsive_image %}` tag (apps/core/templatetags/media_tags.py)
which reads the manifest and renders <picture>/<img srcset sizes width height>.
If the manifest does not exist (variants not generated yet), the tag falls
back to the original URL, so nothing breaks.

Originals are kept untouched to preserve print/archive quality.
"""
import json
import logging
import os
from pathlib import PurePosixPath

from django.core.cache import cache
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage

logger = logging.getLogger(__name__)

VARIANT_WIDTHS = (480, 800, 1200, 1920)
WEBP_QUALITY = 80
MANIFEST_CACHE_TIMEOUT = 60 * 60 * 6
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.tif', '.tiff', '.bmp'}


def _paths(name):
    """Return (opt_dir, stem) for a storage-relative file name."""
    p = PurePosixPath(name)
    return str(p.parent / '_opt'), p.stem


def variant_name(name, width):
    opt_dir, stem = _paths(name)
    return f'{opt_dir}/{stem}-{width}.webp'


def manifest_name(name):
    opt_dir, stem = _paths(name)
    return f'{opt_dir}/{stem}.json'


def _cache_key(name):
    return 'imgmanifest:' + name


def get_manifest(name, storage=None):
    """Return the manifest dict for an image name, or None if not generated."""
    if not name:
        return None
    key = _cache_key(name)
    cached = cache.get(key)
    if cached is not None:
        return cached or None
    storage = storage or default_storage
    data = {}
    mname = manifest_name(name)
    try:
        if storage.exists(mname):
            with storage.open(mname, 'rb') as fh:
                data = json.loads(fh.read().decode('utf-8'))
    except Exception:  # corrupted / unreadable manifest -> treat as missing
        logger.warning('Unreadable image manifest %s', mname, exc_info=True)
        data = {}
    cache.set(key, data, MANIFEST_CACHE_TIMEOUT)
    return data or None


def is_image_name(name):
    return os.path.splitext(name or '')[1].lower() in IMAGE_EXTENSIONS


def generate_variants(name, storage=None, force=False, widths=VARIANT_WIDTHS):
    """
    Create WebP variants + manifest for the stored image `name`.
    Returns the manifest dict, or None if the file is not a readable image.
    """
    from PIL import Image, ImageOps

    storage = storage or default_storage
    if not name or not is_image_name(name) or '/_opt/' in name:
        return None
    if not force:
        existing = get_manifest(name, storage)
        if existing:
            return existing
    try:
        with storage.open(name, 'rb') as fh:
            img = Image.open(fh)
            img.load()
    except Exception:
        logger.warning('Cannot open image %s for optimisation', name, exc_info=True)
        return None

    img = ImageOps.exif_transpose(img)
    if img.mode in ('P', 'LA', 'L'):
        img = img.convert('RGBA' if 'A' in img.getbands() or img.mode == 'P' else 'RGB')
    elif img.mode not in ('RGB', 'RGBA'):
        img = img.convert('RGB')

    orig_w, orig_h = img.size
    made = []
    for width in sorted(set(widths)):
        if width > orig_w and made:
            break  # never upscale; keep at least one variant
        target_w = min(width, orig_w)
        target_h = max(1, round(orig_h * target_w / orig_w))
        resized = img if target_w == orig_w else img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        from io import BytesIO
        buf = BytesIO()
        resized.save(buf, 'WEBP', quality=WEBP_QUALITY, method=6)
        vname = variant_name(name, width)
        if storage.exists(vname):
            storage.delete(vname)
        storage.save(vname, ContentFile(buf.getvalue()))
        made.append(width)
        if target_w == orig_w:
            break

    manifest = {'w': orig_w, 'h': orig_h, 'v': made}
    mname = manifest_name(name)
    if storage.exists(mname):
        storage.delete(mname)
    storage.save(mname, ContentFile(json.dumps(manifest).encode('utf-8')))
    cache.set(_cache_key(name), manifest, MANIFEST_CACHE_TIMEOUT)
    return manifest


def delete_variants(name, storage=None):
    storage = storage or default_storage
    manifest = get_manifest(name, storage) or {}
    for width in manifest.get('v', VARIANT_WIDTHS):
        vname = variant_name(name, width)
        try:
            if storage.exists(vname):
                storage.delete(vname)
        except Exception:
            pass
    try:
        if storage.exists(manifest_name(name)):
            storage.delete(manifest_name(name))
    except Exception:
        pass
    cache.delete(_cache_key(name))


def build_sources(name, storage=None):
    """
    Return a dict describing the responsive sources for templates:
        {'srcset': 'url 480w, url 800w', 'src': <best fallback url>,
         'width': int|None, 'height': int|None, 'largest': url}
    or None if no manifest.
    """
    storage = storage or default_storage
    manifest = get_manifest(name, storage)
    if not manifest or not manifest.get('v'):
        return None
    w, h = manifest.get('w'), manifest.get('h')
    entries = []
    for width in manifest['v']:
        real_w = min(width, w) if w else width
        entries.append((real_w, storage.url(variant_name(name, width))))
    srcset = ', '.join(f'{url} {real_w}w' for real_w, url in entries)
    # medium-size fallback for the `src` attribute
    fallback = entries[0][1]
    for real_w, url in entries:
        if real_w <= 1200:
            fallback = url
    return {'srcset': srcset, 'src': fallback, 'width': w, 'height': h, 'largest': entries[-1][1]}
