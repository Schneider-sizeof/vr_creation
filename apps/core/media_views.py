"""
Media file serving for deployments where Django (Passenger/Gunicorn) serves
/media/ itself.

Improvements over django.views.static.serve:
  * Cache-Control headers (30 days) so repeat visits do not re-download images/videos;
  * HTTP Range support (206 Partial Content) — required by Safari/iOS to play
    MP4 videos, and lets browsers stream the hero video instead of downloading it whole;
  * Conditional requests (If-Modified-Since -> 304) are kept from Django's serve().
If Apache/Nginx serves /media/ directly, this view is simply never reached.
"""
import mimetypes
import os
import re
from pathlib import Path

from django.http import FileResponse, Http404, HttpResponse
from django.utils._os import safe_join
from django.utils.http import http_date
from django.views.static import serve

MEDIA_MAX_AGE = 60 * 60 * 24 * 30
RANGE_RE = re.compile(r'bytes=(\d*)-(\d*)$')


def serve_media(request, path, document_root=None):
    try:
        full_path = Path(safe_join(document_root, path))
    except Exception:
        raise Http404('Invalid path')
    if not full_path.is_file():
        raise Http404('Not found')

    range_header = request.META.get('HTTP_RANGE', '').strip()
    match = RANGE_RE.match(range_header) if range_header else None
    if match:
        size = full_path.stat().st_size
        start_s, end_s = match.groups()
        if start_s == '' and end_s == '':
            match = None
        else:
            if start_s == '':
                start = max(0, size - int(end_s))
                end = size - 1
            else:
                start = int(start_s)
                end = int(end_s) if end_s else size - 1
            end = min(end, size - 1)
            if start > end or start >= size:
                resp = HttpResponse(status=416)
                resp['Content-Range'] = f'bytes */{size}'
                return resp
            length = end - start + 1
            fh = open(full_path, 'rb')
            fh.seek(start)
            content_type, _ = mimetypes.guess_type(str(full_path))
            resp = FileResponse(_limited(fh, length), status=206,
                                content_type=content_type or 'application/octet-stream')
            resp['Content-Length'] = str(length)
            resp['Content-Range'] = f'bytes {start}-{end}/{size}'
            resp['Accept-Ranges'] = 'bytes'
            resp['Last-Modified'] = http_date(full_path.stat().st_mtime)
            resp['Cache-Control'] = f'public, max-age={MEDIA_MAX_AGE}'
            return resp

    response = serve(request, path, document_root=document_root)
    response['Accept-Ranges'] = 'bytes'
    if response.status_code in (200, 304):
        response['Cache-Control'] = f'public, max-age={MEDIA_MAX_AGE}'
    return response


def _limited(fh, length, chunk=64 * 1024):
    try:
        remaining = length
        while remaining > 0:
            data = fh.read(min(chunk, remaining))
            if not data:
                break
            remaining -= len(data)
            yield data
    finally:
        fh.close()
