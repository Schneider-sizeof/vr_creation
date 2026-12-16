from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase

from apps.sectors.models import SectorPage


class SectorPageTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_seeded_pages_are_drafts_and_not_public(self):
        self.assertEqual(SectorPage.objects.count(), 7)
        self.assertFalse(SectorPage.objects.filter(status='published').exists())
        self.assertEqual(self.client.get('/fr/secteurs/').status_code, 404)
        self.assertEqual(self.client.get('/fr/secteurs/architectes/').status_code, 404)
        self.assertNotIn('/secteurs/', self.client.get('/fr/').content.decode())

    def test_staff_preview_is_noindex(self):
        user = get_user_model().objects.create_user('staff', password='x', is_staff=True)
        self.client.force_login(user)
        resp = self.client.get('/fr/secteurs/architectes/')
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode()
        self.assertIn('noindex', html)
        self.assertNotIn('hreflang', html)

    def test_published_page_languages(self):
        page = SectorPage.objects.get(slug_fr='architectes')
        page.status = 'published'
        page.save()
        fr = self.client.get('/fr/secteurs/architectes/')
        self.assertEqual(fr.status_code, 200)
        html = fr.content.decode()
        self.assertIn('FAQPage', html)
        self.assertIn('hreflang="en"', html)
        self.assertNotIn('hreflang="ar-MA"', html)  # no Arabic content yet
        self.assertIn('?secteur=architecture', html)
        self.assertEqual(self.client.get('/ar/secteurs/architectes/').status_code, 404)
        self.assertIn('/fr/secteurs/', self.client.get('/fr/').content.decode())  # footer link
        self.assertIn('/fr/secteurs/architectes/', self.client.get('/sitemap.xml').content.decode())
