"""
Safe rendering of article bodies.

Articles are written in Markdown (the Gemini generator outputs Markdown) or in
legacy HTML. Both are converted to HTML by python-markdown (raw HTML blocks
pass through) and then sanitized with nh3 (allow-list), so that a pasted
<script>, inline event handler or javascript: URL can never reach visitors.
"""
import re

import markdown
import nh3
from django.utils.html import strip_tags

ALLOWED_TAGS = {
    'a', 'abbr', 'b', 'blockquote', 'br', 'code', 'dd', 'del', 'details', 'div', 'dl', 'dt',
    'em', 'figcaption', 'figure', 'h2', 'h3', 'h4', 'h5', 'h6', 'hr', 'i', 'img', 'li',
    'mark', 'ol', 'p', 'pre', 's', 'small', 'span', 'strong', 'sub', 'summary', 'sup',
    'table', 'tbody', 'td', 'tfoot', 'th', 'thead', 'tr', 'u', 'ul',
}
ALLOWED_ATTRIBUTES = {
    'a': {'href', 'title', 'target'},
    'img': {'src', 'alt', 'title', 'width', 'height', 'loading', 'decoding'},
    'td': {'colspan', 'rowspan'},
    'th': {'colspan', 'rowspan', 'scope'},
    'h2': {'id'}, 'h3': {'id'}, 'h4': {'id'},
    '*': {'class'},
}
URL_SCHEMES = {'http', 'https', 'mailto', 'tel'}

_H1 = re.compile(r'<(/?)h1(\s[^>]*)?>', re.I)
_IMG = re.compile(r'<img(?![^>]*\bloading=)', re.I)


def render_markdown(text):
    """Markdown/HTML → sanitized HTML (string, not yet marked safe)."""
    if not text:
        return ''
    html = markdown.markdown(
        text,
        extensions=['extra', 'sane_lists', 'smarty', 'toc'],
        extension_configs={'toc': {'permalink': False}},
        output_format='html',
    )
    # The page already has its <h1> (hero): demote any H1 in the body.
    html = _H1.sub(lambda m: f'<{m.group(1)}h2{m.group(2) or ""}>', html)
    html = nh3.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        url_schemes=URL_SCHEMES,
        link_rel='noopener noreferrer',
    )
    # Images in the body are never the LCP element.
    return _IMG.sub('<img loading="lazy" decoding="async"', html)


def word_count(text):
    if not text:
        return 0
    plain = strip_tags(markdown.markdown(text, extensions=['extra']))
    return len(re.findall(r'\w+', plain))


def reading_minutes(words, wpm=200):
    return max(1, round(words / wpm)) if words else 1
