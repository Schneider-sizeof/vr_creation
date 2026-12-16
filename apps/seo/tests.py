"""
SEO regression tests: hreflang built from translated objects, canonical
redirects, broken-link redirects, 404, robots.txt, sitemap, meta language,
mojibake repair.
"""
import re

from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone

from apps.blog.models import Article
from apps.portfolio.models import Project
from apps.seo.text_repair import repair_mojibake

AR_SLUG = 'fyl-lbhr-labyd-lmtost-km-khs-fkhr'


def alternates(html):
    return dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', html))


def canonical(html):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    return m.group(1) if m else None


class HreflangTests(TestCase):
    def setUp(self):
        cache.clear()
        self.project = Project.objects.create(
            title='Villa Test', title_fr='Villa Test', title_en='Test Villa', title_ar='فيلا اختبار',
            slug='villa-test-seo', slug_fr='villa-test-seo', slug_en='villa-test-seo', slug_ar=AR_SLUG,
            description='Desc', description_fr='Desc', description_en='Desc', description_ar='وصف',
        )

    def test_reciprocal_hreflang_with_translated_slug(self):
        expected = {
            'fr-MA': 'https://vrcreationcompany.com/fr/realisations/villa-test-seo/',
            'en': 'https://vrcreationcompany.com/en/realisations/villa-test-seo/',
            'ar-MA': f'https://vrcreationcompany.com/ar/realisations/{AR_SLUG}/',
            'x-default': 'https://vrcreationcompany.com/fr/realisations/villa-test-seo/',
        }
        for lang, path in (('fr', '/fr/realisations/villa-test-seo/'), ('en', '/en/realisations/villa-test-seo/'),
                           ('ar', f'/ar/realisations/{AR_SLUG}/')):
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 200, path)
            html = resp.content.decode()
            self.assertEqual(alternates(html), expected, lang)
            self.assertEqual(canonical(html), 'https://vrcreationcompany.com' + path)
            self.assertIn(f'lang="{lang}"', html)
        self.assertIn('dir="rtl"', self.client.get(f'/ar/realisations/{AR_SLUG}/').content.decode())

    def test_wrong_language_slug_redirects_301(self):
        resp = self.client.get(f'/fr/realisations/{AR_SLUG}/')
        self.assertEqual(resp.status_code, 301)
        self.assertEqual(resp['Location'], '/fr/realisations/villa-test-seo/')
        resp = self.client.get('/ar/realisations/villa-test-seo/')
        self.assertEqual(resp.status_code, 301)
        self.assertEqual(resp['Location'], f'/ar/realisations/{AR_SLUG}/')

    def test_old_case_study_links_redirect_to_project(self):
        for lang in ('fr', 'en'):
            resp = self.client.get(f'/{lang}/etudes-de-cas/villa-test-seo/')
            self.assertEqual(resp.status_code, 301)
            self.assertEqual(resp['Location'], f'/{lang}/realisations/villa-test-seo/')

    def test_unknown_pages_are_real_404_noindex(self):
        for path in ('/fr/etudes-de-cas/nexiste-pas/', '/fr/page-inexistante/', '/fr/realisations/nexiste-pas/'):
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 404, path)
        html = self.client.get('/fr/page-inexistante/').content.decode()
        self.assertIn('noindex', html)
        self.assertNotIn('hreflang', html)


class RobotsSitemapTests(TestCase):
    def test_robots_txt(self):
        resp = self.client.get('/robots.txt')
        self.assertEqual(resp.status_code, 200)
        body = resp.content.decode()
        self.assertIn('Sitemap: https://vrcreationcompany.com/sitemap.xml', body)
        self.assertIn('Allow: /static/', body)
        self.assertNotIn('Disallow: /static', body)
        self.assertIn('Disallow: /vrcreation_dashboard/', body)

    def test_sitemap_excludes_drafts_and_untranslated(self):
        Article.objects.create(title='Brouillon', slug='brouillon-seo-test', excerpt='x', content='x',
                               published_date=timezone.now(), status='draft')
        Article.objects.create(title='Publié FR', title_fr='Publié FR', slug='publie-fr-seo-test',
                               slug_fr='publie-fr-seo-test', excerpt='x', content='Texte', content_fr='Texte',
                               published_date=timezone.now(), status='published')
        resp = self.client.get('/sitemap.xml')
        self.assertEqual(resp.status_code, 200)
        xml = resp.content.decode()
        self.assertNotIn('brouillon-seo-test', xml)
        self.assertIn('/fr/blog/publie-fr-seo-test/', xml)
        self.assertNotIn('/en/blog/publie-fr-seo-test/', xml)
        self.assertNotIn('/secteurs/', xml)  # all sector pages are drafts
        self.assertNotIn('/merci/', xml)
        self.assertIn('hreflang="x-default"', xml)

    def test_untranslated_article_is_noindex_in_other_language(self):
        Article.objects.create(title='Seulement FR', title_fr='Seulement FR', slug='seulement-fr',
                               slug_fr='seulement-fr', excerpt='x', content='Texte', content_fr='Texte',
                               published_date=timezone.now(), status='published')
        fr = self.client.get('/fr/blog/seulement-fr/').content.decode()
        en = self.client.get('/en/blog/seulement-fr/').content.decode()
        self.assertIn('content="index', fr)
        self.assertIn('noindex', en)


class MetaLanguageTests(TestCase):
    def test_service_meta_title_uses_page_language(self):
        from apps.services.models import Service
        Service.objects.create(
            title='Service FR', title_fr='Service FR', title_en='English service',
            slug='service-meta-test', slug_fr='service-meta-test', slug_en='service-meta-test',
            short_description='Desc FR', short_description_fr='Desc FR', short_description_en='English desc',
            full_description='x', meta_title='Titre SEO FR', meta_title_fr='Titre SEO FR',
        )
        html = self.client.get('/en/services/service-meta-test/').content.decode()
        title = re.search(r'<title>(.*?)</title>', html).group(1)
        self.assertIn('English service', title)
        self.assertNotIn('Titre SEO FR', title)

    def test_titles_are_not_mojibake(self):
        for path in ('/fr/', '/en/', '/ar/', '/fr/services/', '/fr/contact/'):
            html = self.client.get(path).content.decode()
            title = re.search(r'<title>(.*?)</title>', html, re.S).group(1)
            self.assertIsNone(re.search('Ã|Ù†|Ø§', title), f'{path}: {title}')


class TextRepairTests(TestCase):
    def test_repair(self):
        self.assertEqual(repair_mojibake('ModÃ©lisation 3D Ã\xa0 Tanger'), 'Modélisation 3D à Tanger')
        self.assertEqual(repair_mojibake('Ø§Ù\x81ØªØ±Ø§Ø¶ÙŠØ©'), 'افتراضية')
        self.assertEqual(repair_mojibake('Déjà correct'), 'Déjà correct')
        self.assertEqual(repair_mojibake(None), None)
