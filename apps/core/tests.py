"""
Tests for Core app - Home page and Strategic Successes.
"""
import re

from django.test import TestCase, Client
from django.urls import reverse
from apps.core.models import StrategicSuccess


class StrategicSuccessTestCase(TestCase):
    def setUp(self):
        self.client = Client()

    def test_homepage_with_db_strategic_successes(self):
        # We seeded 4 strategic successes via migration 0016
        self.assertTrue(StrategicSuccess.objects.filter(is_active=True).exists())
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Exemples de succès stratégiques')
        self.assertContains(response, 'Projet immobilier')
        self.assertContains(response, 'Villa en construction')
        self.assertContains(response, 'Magasin ou concept-store')

    def test_homepage_fallback_when_empty_db(self):
        StrategicSuccess.objects.all().delete()
        self.assertEqual(StrategicSuccess.objects.count(), 0)

        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Exemples de succès stratégiques')
        # Even with empty DB, fallback strategic successes are displayed!
        self.assertContains(response, 'Projet immobilier')
        self.assertContains(response, 'Villa en construction')
        self.assertContains(response, 'Magasin ou concept-store')

    def test_multilingual_homepage_strategic_successes(self):
        # English
        resp_en = self.client.get('/en/')
        self.assertEqual(resp_en.status_code, 200)

        # Arabic
        resp_ar = self.client.get('/ar/')
        self.assertEqual(resp_ar.status_code, 200)


class MediaAndPerformanceTestCase(TestCase):
    def test_base_has_no_render_blocking_cdn(self):
        html = self.client.get('/fr/').content.decode()
        self.assertNotIn('cdn.tailwindcss.com', html)
        self.assertNotIn('cdnjs.cloudflare.com', html)
        self.assertNotIn('flagcdn.com', html)

    def test_consent_mode_default_denied(self):
        html = self.client.get('/fr/').content.decode()
        # Defaults computed from the consent cookie: 'denied' unless granted.
        self.assertIn("c && c.analytics ? 'granted' : 'denied'", html)
        self.assertIn("c && c.marketing ? 'granted' : 'denied'", html)
        self.assertRegex(html, r"gtag\('consent',\s*'default'")

    def test_cookie_banner_optional_boxes_unchecked(self):
        html = self.client.get('/fr/').content.decode()
        for box in re.findall(r'<input[^>]+id="cookie-(?:analytics|marketing)"[^>]*>', html):
            self.assertNotIn('checked', box)

    def test_media_view_supports_range(self):
        import os
        import tempfile
        from django.test import override_settings
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, 'site'))
            with open(os.path.join(tmp, 'site', 'v.mp4'), 'wb') as fh:
                fh.write(b'0123456789' * 100)
            from apps.core.media_views import serve_media
            from django.test import RequestFactory
            with override_settings(MEDIA_ROOT=tmp):
                req = RequestFactory().get('/media/site/v.mp4', HTTP_RANGE='bytes=0-99')
                resp = serve_media(req, 'site/v.mp4', document_root=tmp)
                self.assertEqual(resp.status_code, 206)
                self.assertEqual(resp['Content-Range'], 'bytes 0-99/1000')
                self.assertEqual(resp['Accept-Ranges'], 'bytes')
                from django.http import Http404
                with self.assertRaises(Http404):
                    serve_media(RequestFactory().get('/media/../x'), '../settings.py', document_root=tmp)

    def test_responsive_image_tag_without_variants(self):
        from django.template import Context, Template
        out = Template('{% load media_tags %}{% responsive_image "/static/img/strategic/projet-immobilier.webp" alt="A" %}').render(Context())
        self.assertIn('src="/static/img/strategic/projet-immobilier.webp"', out)
        self.assertIn('alt="A"', out)
        self.assertIn('loading="lazy"', out)


class AboutPageTests(TestCase):
    def test_team_section_removed(self):
        from apps.core.models import TeamMember
        TeamMember.objects.create(name='Membre Test', role='Artiste 3D')
        from django.utils import translation
        for lang in ('fr', 'en', 'ar'):
            with translation.override(lang):
                url = reverse('core:about')
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, url)
            html = resp.content.decode()
            self.assertNotIn('Membre Test', html, lang)
            self.assertNotIn('Les talents derrière vos créations', html)
