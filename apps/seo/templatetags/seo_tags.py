"""
SEO template tags: meta tags, canonical, hreflang, JSON-LD.

Principles
  * canonical = self-referencing absolute URL of the current language version;
  * hreflang alternates are built from the translated objects (apps/seo/i18n.py),
    never by swapping the language prefix of the current URL;
  * a single business entity with a stable @id (SITE_URL/#organization) that all
    other schemas reference (Service.provider, BlogPosting.publisher, ...);
  * structured data only describes what is visible on the page — no ratings,
    reviews or invented commercial data.
"""
import json
import re

from django import template
from django.conf import settings
from django.urls import reverse
from django.utils import translation
from django.utils.html import escape, strip_tags
from django.utils.safestring import mark_safe
from django.utils.translation import get_language, gettext

from apps.seo.i18n import HREFLANG_MAP, localize_links, localize_path, page_alternates, seo_object_from_context

register = template.Library()

LOCALE_MAP = {'fr': 'fr_MA', 'en': 'en_US', 'ar': 'ar_MA'}
INLANGUAGE_MAP = {'fr': 'fr-MA', 'en': 'en', 'ar': 'ar-MA'}

# Default social image per page type (used only when neither the PageSEO entry
# nor the page object defines one).
PAGE_OG_IMAGES = {
    'home': '/static/img/strategic/projet-immobilier.jpg',
    'about': '/media/site/hero/vitrage-panoramique-coulissant-accordeon.jpeg',
    'services': '/media/services/visites-virtuelles-featured.webp',
    'portfolio': '/media/portfolio/projet-immobilier.webp',
    'case_studies': '/media/case_studies/projet-immobilier.webp',
    'virtual_tours': '/media/services/captures-360-featured.webp',
    'blog': '/static/img/strategic/magasin-concept-store.jpg',
    'promotions': '/static/img/promotions/offre-performance.jpg',
    'contact': '/media/services/espace-bureau.webp',
    'sitemap': '/static/img/strategic/villa-en-construction.jpg',
    'city_hub': '/media/services/visites-virtuelles-featured.webp',
    'city_detail': '/media/services/visites-virtuelles-featured.webp',
}


def _base_url():
    return getattr(settings, 'SITE_URL', 'https://vrcreationcompany.com').rstrip('/')


def org_id():
    return f'{_base_url()}/#organization'


def website_id():
    return f'{_base_url()}/#website'


def _abs(url):
    if not url:
        return ''
    return url if url.startswith('http') else _base_url() + url


def _clean(text, limit=None):
    text = strip_tags(str(text or '')).replace('\r', ' ').replace('\n', ' ')
    text = ' '.join(text.split())
    if limit and len(text) > limit:
        text = text[:limit - 3].rsplit(' ', 1)[0] + '...'
    return text


def _ld(data):
    payload = json.dumps(data, ensure_ascii=False, indent=None, separators=(',', ':'))
    payload = payload.replace('</', '<\\/')  # never close the <script> early
    return mark_safe(f'<script type="application/ld+json">{payload}</script>')


def _image_url(field):
    try:
        return _abs(field.url) if field else ''
    except Exception:
        return ''


# ---------------------------------------------------------------------------
# <title>, meta description, canonical, robots, Open Graph, Twitter
# ---------------------------------------------------------------------------
def _lang_value(obj, field, lang):
    """Value of `field` in `lang` without modeltranslation fallback."""
    if hasattr(obj, f'{field}_{lang}'):
        return getattr(obj, f'{field}_{lang}', '') or ''
    return getattr(obj, field, '') or ''


@register.simple_tag(takes_context=True)
def seo_meta_tags(context):
    request = context.get('request')
    page_seo = context.get('page_seo')
    site_settings = context.get('site_settings')

    title = description = og_image = keywords = ''
    no_index = bool(context.get('noindex'))

    lang = get_language() or 'fr'
    if page_seo:
        title = _lang_value(page_seo, 'meta_title', lang) or page_seo.meta_title or ''
        description = _lang_value(page_seo, 'meta_description', lang) or page_seo.meta_description or ''
        keywords = getattr(page_seo, 'keywords', '') or ''
        if page_seo.og_image:
            og_image = _image_url(page_seo.og_image)
        no_index = no_index or page_seo.no_index

    obj = seo_object_from_context(context)
    if obj is not None:
        # Prefer values written in the current language; the French
        # modeltranslation fallback is used only if nothing exists in it
        # (avoids e.g. an English page with a French <title>).
        if not title:
            title_fields = ('meta_title', 'title', 'hero_title', 'name')
            title = next((v for v in (_lang_value(obj, f, lang) for f in title_fields) if v), '') or next(
                (v for v in (getattr(obj, f, '') for f in title_fields) if v), '')
        if not description:
            candidates = ('meta_description', 'short_description', 'hero_description', 'excerpt',
                          'description', 'problem', 'value_proposition')
            description = next((v for v in (_lang_value(obj, f, lang) for f in candidates) if v), '') or next(
                (v for v in (getattr(obj, f, '') for f in candidates) if v), '')
        if not og_image:
            og_image = _image_url(getattr(obj, 'featured_image', None) or getattr(obj, 'hero_image', None))
        no_index = no_index or bool(getattr(obj, 'seo_noindex', False))

    if not title and context.get('page_title'):
        title = context.get('page_title')
    if not description and context.get('page_desc'):
        description = context.get('page_desc')

    # Page-type social image when neither the PageSEO entry nor the object has one.
    page_id = context.get('page_identifier') or (page_seo.page_identifier if page_seo else '')
    if not og_image and page_id in PAGE_OG_IMAGES:
        og_image = _abs(PAGE_OG_IMAGES[page_id])
    if not og_image and site_settings and site_settings.default_og_image:
        og_image = _image_url(site_settings.default_og_image)
    if not og_image:
        og_image = _abs('/static/img/strategic/projet-immobilier.jpg')

    description = _clean(description, 160)

    brand_suffix = ' | VR Creation'
    if title:
        title = _clean(title)
        if 'VR Creation' in title:
            full_title = title
        elif len(title) + len(brand_suffix) <= 60:
            full_title = f'{title}{brand_suffix}'
        else:
            full_title = title
        if len(full_title) > 60:
            clean_words = full_title[:60].rsplit(' ', 1)[0]
            full_title = clean_words if len(clean_words) >= 40 else full_title[:57] + '...'
        # Open Graph / Twitter titles can be longer than the <title> (up to ~90 chars).
        if 'VR Creation' in title or len(title) + len(brand_suffix) > 90:
            social_title = title
        else:
            social_title = f'{title}{brand_suffix}'
    else:
        full_title = social_title = 'VR Creation | Studio 3D Tanger'

    current_url = _base_url() + (request.path if request else '/')
    canonical = current_url  # always self-referencing (one canonical per language version)

    lang = get_language() or 'fr'
    site_name = (site_settings.site_name if site_settings else '') or 'VR Creation Company'
    og_type = 'article' if context.get('article') is not None else 'website'

    e_title, e_desc, e_social = escape(full_title), escape(description), escape(social_title)
    parts = [f'<title>{e_title}</title>']
    if description:
        parts.append(f'<meta name="description" content="{e_desc}">')
    parts.append(f'<link rel="canonical" href="{escape(canonical)}">')
    if no_index:
        parts.append('<meta name="robots" content="noindex, follow">')
    else:
        parts.append('<meta name="robots" content="index, follow, max-image-preview:large">')

    gsc_id = (site_settings.google_search_console_id if site_settings else '') or getattr(settings, 'GOOGLE_SEARCH_CONSOLE_ID', '')
    if gsc_id:
        parts.append(f'<meta name="google-site-verification" content="{escape(gsc_id)}">')

    parts.append(f'<meta property="og:title" content="{e_social}">')
    parts.append(f'<meta property="og:type" content="{og_type}">')
    article = context.get('article')
    if article is not None:
        if getattr(article, 'published_date', None):
            parts.append(f'<meta property="article:published_time" content="{article.published_date.isoformat()}">')
        modified = getattr(article, 'content_updated_at', None) or getattr(article, 'updated_at', None)
        if modified:
            parts.append(f'<meta property="article:modified_time" content="{modified.isoformat()}">')
        author_obj = getattr(article, 'author_profile', None)
        author_name = author_obj.name if author_obj is not None else (getattr(article, 'author', '') or '')
        if author_name:
            parts.append(f'<meta property="article:author" content="{escape(author_name)}">')
    parts.append(f'<meta property="og:url" content="{escape(current_url)}">')
    parts.append(f'<meta property="og:site_name" content="{escape(site_name)}">')
    parts.append(f'<meta property="og:locale" content="{LOCALE_MAP.get(lang, "fr_MA")}">')
    for l_code, l_locale in LOCALE_MAP.items():
        if l_code != lang:
            parts.append(f'<meta property="og:locale:alternate" content="{l_locale}">')
    if description:
        parts.append(f'<meta property="og:description" content="{e_desc}">')
    if og_image:
        parts.append(f'<meta property="og:image" content="{escape(og_image)}">')
    parts.append('<meta name="twitter:card" content="summary_large_image">')
    parts.append(f'<meta name="twitter:title" content="{e_social}">')
    if description:
        parts.append(f'<meta name="twitter:description" content="{e_desc}">')
    if og_image:
        parts.append(f'<meta name="twitter:image" content="{escape(og_image)}">')
    return mark_safe('\n    '.join(parts))


# ---------------------------------------------------------------------------
# hreflang + language switcher
# ---------------------------------------------------------------------------
@register.simple_tag(takes_context=True)
def hreflang_tags(context):
    if context.get('noindex'):
        return ''
    page_seo = context.get('page_seo')
    if page_seo and getattr(page_seo, 'no_index', False):
        return ''
    alternates = page_alternates(context)
    if len(alternates) < 2:
        return ''
    base = _base_url()
    parts = []
    for lang, path in alternates.items():
        parts.append(f'<link rel="alternate" hreflang="{HREFLANG_MAP.get(lang, lang)}" href="{escape(base + path)}">')
    default = alternates.get(settings.LANGUAGE_CODE) or next(iter(alternates.values()))
    parts.append(f'<link rel="alternate" hreflang="x-default" href="{escape(base + default)}">')
    return mark_safe('\n    '.join(parts))


@register.simple_tag(takes_context=True)
def get_translated_url(context, lang_code):
    """URL of the current page in `lang_code` (object-aware); home page of that language as fallback."""
    alternates = page_alternates(context)
    url = alternates.get(lang_code)
    if not url:
        with translation.override(lang_code):
            url = reverse('core:home')
    request = context.get('request')
    query = request.META.get('QUERY_STRING', '') if request else ''
    if query and alternates.get(lang_code):
        url += '?' + query
    return url


@register.filter
def localize_internal_links(html):
    """Rewrite internal links of DB rich text (written with /fr/ URLs) for the current language."""
    return mark_safe(localize_links(str(html or '')))


# ---------------------------------------------------------------------------
# JSON-LD
# ---------------------------------------------------------------------------
def _business_entity(site_settings, full=True):
    base = _base_url()
    s = site_settings
    data = {
        '@type': ['Organization', 'ProfessionalService'],
        '@id': org_id(),
        'name': 'VR Creation Company',
        'alternateName': 'VR Creation',
        'url': f'{base}/',
    }
    if not full:
        return data
    if s and s.logo:
        data['logo'] = _image_url(s.logo)
        data['image'] = data['logo']
    else:
        data['image'] = _abs('/static/img/favicon-512x512.png')
    if s:
        if s.phone_e164:
            data['telephone'] = s.phone_e164
        if s.email:
            data['email'] = s.email
        address = {'@type': 'PostalAddress'}
        for key, attr in (('streetAddress', 'street_address'), ('postalCode', 'postal_code'),
                          ('addressLocality', 'address_locality'), ('addressRegion', 'address_region'),
                          ('addressCountry', 'address_country')):
            value = getattr(s, attr, '')
            if value:
                address[key] = value
        if len(address) > 1:
            data['address'] = address
        if s.latitude is not None and s.longitude is not None:
            data['geo'] = {'@type': 'GeoCoordinates', 'latitude': float(s.latitude), 'longitude': float(s.longitude)}
        cities = s.service_area_list
        if cities:
            data['areaServed'] = [{'@type': 'City', 'name': c} for c in cities] + [
                {'@type': 'AdministrativeArea', 'name': s.address_region or 'Tanger-Tétouan-Al Hoceïma'}]
        same_as = []
        for field in ('social_instagram', 'social_linkedin', 'social_facebook', 'social_youtube',
                      'social_tiktok', 'social_twitter', 'social_behance', 'google_business_url'):
            url = getattr(s, field, '')
            if url and url not in same_as:
                same_as.append(url)
        if same_as:
            data['sameAs'] = same_as
        if s.tagline:
            data['slogan'] = s.tagline
    data['knowsAbout'] = [
        'Modélisation 3D architecturale', 'Rendu 3D photoréaliste', 'Visite virtuelle 360°',
        'Capture 360° / numérisation d’espaces', 'Photographie architecturale',
        'Animation 3D et motion design', 'Branding', 'Marketing immobilier',
    ]
    return data


@register.simple_tag(takes_context=True)
def jsonld_local_business(context):
    """Site-wide graph: the business entity (stable @id) + the WebSite."""
    site_settings = context.get('site_settings')
    graph = [
        _business_entity(site_settings),
        {
            '@type': 'WebSite',
            '@id': website_id(),
            'url': f'{_base_url()}/',
            'name': 'VR Creation',
            'inLanguage': [INLANGUAGE_MAP[c] for c, _n in settings.LANGUAGES],
            'publisher': {'@id': org_id()},
        },
    ]
    return _ld({'@context': 'https://schema.org', '@graph': graph})


# Kept for backward compatibility with older templates.
jsonld_organization = register.simple_tag(takes_context=True, name='jsonld_organization')(jsonld_local_business)


@register.simple_tag(takes_context=True)
def jsonld_website(context):
    """The WebSite node is already part of the site-wide graph emitted by
    jsonld_local_business (same @id); emitting it twice would duplicate it."""
    return ''


@register.simple_tag(takes_context=True)
def jsonld_breadcrumb(context, *breadcrumbs):
    """
    {% jsonld_breadcrumb "Services" "/fr/services/" service.title "" %}
    Pairs of (label, url). Labels are translated (gettext) and /fr/ URLs are
    converted to the current language. Empty url = current page.
    """
    request = context.get('request')
    lang = get_language() or 'fr'
    with translation.override(lang):
        home = reverse('core:home')
    items = [{'@type': 'ListItem', 'position': 1, 'name': gettext('Accueil'), 'item': _abs(home)}]
    pos = 2
    for i in range(0, len(breadcrumbs), 2):
        name = str(breadcrumbs[i])
        url = str(breadcrumbs[i + 1]) if i + 1 < len(breadcrumbs) else ''
        item = {'@type': 'ListItem', 'position': pos, 'name': gettext(name) if name else name}
        if url:
            item['item'] = _abs(localize_path(url, lang))
        elif request is not None:
            item['item'] = _abs(request.path)
        items.append(item)
        pos += 1
    return _ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': items})


@register.simple_tag(takes_context=True)
def jsonld_service(context):
    service = context.get('service')
    if not service:
        return ''
    site_settings = context.get('site_settings')
    data = {
        '@context': 'https://schema.org',
        '@type': 'Service',
        '@id': _abs(service.get_absolute_url()) + '#service',
        'name': service.title,
        'serviceType': service.title,
        'description': _clean(service.short_description or service.full_description, 300),
        'url': _abs(service.get_absolute_url()),
        'provider': {'@id': org_id()},
        'inLanguage': INLANGUAGE_MAP.get(get_language() or 'fr', 'fr-MA'),
    }
    if site_settings and site_settings.service_area_list:
        data['areaServed'] = [{'@type': 'City', 'name': c} for c in site_settings.service_area_list]
    image = _image_url(service.featured_image)
    if image:
        data['image'] = image
    return _ld(data)


@register.simple_tag(takes_context=True)
def jsonld_article(context):
    """BlogPosting for blog articles."""
    article = context.get('article')
    if not article:
        return ''
    author_obj = getattr(article, 'author_profile', None)
    if author_obj is not None:
        author = {'@type': 'Person', 'name': author_obj.name}
        if author_obj.job_title:
            author['jobTitle'] = author_obj.job_title
        if getattr(author_obj, 'profile_url', ''):
            author['url'] = author_obj.profile_url
        author['worksFor'] = {'@id': org_id()}
    else:
        author = {'@id': org_id()} if not article.author or article.author.strip().lower().startswith('vr creation') \
            else {'@type': 'Person', 'name': article.author}
    url = _abs(article.get_absolute_url())
    data = {
        '@context': 'https://schema.org',
        '@type': 'BlogPosting',
        '@id': url + '#article',
        'headline': _clean(article.title, 110),
        'description': _clean(article.excerpt, 300),
        'author': author,
        'publisher': {'@id': org_id()},
        'datePublished': article.published_date.isoformat(),
        'dateModified': (getattr(article, 'content_updated_at', None) or article.updated_at).isoformat(),
        'mainEntityOfPage': url,
        'url': url,
        'inLanguage': INLANGUAGE_MAP.get(get_language() or 'fr', 'fr-MA'),
        'isPartOf': {'@id': website_id()},
    }
    words = getattr(article, 'word_count', None)
    if words:
        data['wordCount'] = words
    if article.category:
        data['articleSection'] = article.category.name
    image = _image_url(article.featured_image)
    if image:
        data['image'] = image
    return _ld(data)


@register.simple_tag(takes_context=True)
def jsonld_project(context):
    """CreativeWork for portfolio projects."""
    project = context.get('project')
    if not project:
        return ''
    url = _abs(project.get_absolute_url())
    data = {
        '@context': 'https://schema.org',
        '@type': 'CreativeWork',
        '@id': url + '#work',
        'name': project.title,
        'description': _clean(project.description, 300),
        'url': url,
        'creator': {'@id': org_id()},
        'inLanguage': INLANGUAGE_MAP.get(get_language() or 'fr', 'fr-MA'),
    }
    if project.sector:
        data['genre'] = project.sector.name
    location = getattr(project, 'location', '')
    if location:
        data['locationCreated'] = {'@type': 'Place', 'name': location}
    if project.date:
        data['dateCreated'] = project.date.isoformat()
    image = _image_url(project.featured_image)
    if image:
        data['image'] = image
    return _ld(data)


@register.simple_tag(takes_context=True)
def jsonld_faq(context, faqs=None):
    """FAQPage from (question, answer) pairs or dicts — must mirror the visible FAQ."""
    if not faqs:
        return ''
    entities = []
    for item in faqs:
        if isinstance(item, dict):
            q, a = item.get('question') or item.get('q'), item.get('answer') or item.get('a')
        elif hasattr(item, 'question') and hasattr(item, 'answer'):
            q, a = item.question, item.answer
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            q, a = item[0], item[1]
        else:
            continue
        if q and a:
            entities.append({'@type': 'Question', 'name': _clean(q),
                             'acceptedAnswer': {'@type': 'Answer', 'text': _clean(a)}})
    if not entities:
        return ''
    return _ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': entities})


@register.simple_tag(takes_context=True)
def jsonld_video(context, video_field=None, name='', description='', thumbnail=None, upload_date=None):
    """VideoObject — only rendered when name, description, thumbnail and upload date are all known."""
    if not video_field or not name or not description or not thumbnail or not upload_date:
        return ''
    data = {
        '@context': 'https://schema.org',
        '@type': 'VideoObject',
        'name': _clean(name),
        'description': _clean(description, 300),
        'thumbnailUrl': _image_url(thumbnail) if not isinstance(thumbnail, str) else _abs(thumbnail),
        'uploadDate': upload_date.isoformat() if hasattr(upload_date, 'isoformat') else str(upload_date),
        'contentUrl': _image_url(video_field),
        'publisher': {'@id': org_id()},
    }
    return _ld(data)


@register.filter
def localize_url(url):
    """Internal URL stored in the admin ('/contact/', '/fr/contact/') -> the
    current-language URL, avoiding a 301 hop. External / anchor URLs unchanged."""
    if not url or not isinstance(url, str) or not url.startswith('/') or url.startswith('//'):
        return url
    lang = get_language() or 'fr'
    path = url
    if not re.match(r'^/(fr|en|ar)/', path):
        path = f'/fr{path}'
        try:
            from django.urls import resolve
            with translation.override('fr'):
                resolve(path.split('?')[0].split('#')[0])
        except Exception:
            return url
    base, sep, rest = path.partition('#')
    base, qsep, query = base.partition('?')
    out = localize_path(base, lang)
    return out + (qsep + query if qsep else '') + (sep + rest if sep else '')


@register.simple_tag(takes_context=True)
def jsonld_city(context):
    """Service-area page: a Service offered by the single business entity in that city.

    No separate local business / address is declared for the city: the company
    has one office (Tanger) and travels to the other cities.
    """
    city = context.get('city')
    if not city:
        return ''
    url = _abs(city.get_absolute_url())
    lang = get_language() or 'fr'
    data = {
        '@context': 'https://schema.org',
        '@type': 'Service',
        '@id': url + '#service',
        'name': _clean(city.hero_title or city.meta_title or f'VR Creation — {city.name}'),
        'serviceType': gettext('Modélisation 3D, rendus et visites virtuelles 360°'),
        'description': _clean(city.meta_description or city.hero_description, 300),
        'url': url,
        'provider': {'@id': org_id()},
        'areaServed': {
            '@type': 'City',
            'name': city.name,
            'containedInPlace': {'@type': 'AdministrativeArea', 'name': city.region or 'Tanger-Tétouan-Al Hoceïma'},
        },
        'inLanguage': INLANGUAGE_MAP.get(lang, 'fr-MA'),
    }
    image = _image_url(getattr(city, 'hero_image', None))
    if image:
        data['image'] = image
    return _ld(data)
