"""
Tests for Blog AI post generator, model, and admin views.
"""
import json
from unittest.mock import patch, MagicMock
import requests
from django.test import TestCase, Client, override_settings
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import translation
from apps.blog.models import Article, Category
from apps.blog.services import (
    generate_blog_post_with_gemini,
    _clean_json_text,
    GeminiError,
    GeminiAPIKeyMissingError,
    GeminiTimeoutError,
    GeminiRateLimitError,
    GeminiResponseError,
    GeminiAPIError,
)

User = get_user_model()


class AIJsonCleanTestCase(TestCase):
    def test_clean_json_text_with_fences(self):
        raw = "```json\n{\"title\": \"Mon Titre\", \"excerpt\": \"Mon extrait\", \"content\": \"Mon contenu\"}\n```"
        cleaned = _clean_json_text(raw)
        data = json.loads(cleaned)
        self.assertEqual(data["title"], "Mon Titre")

    def test_clean_json_text_plain(self):
        raw = "{\"title\": \"Titre 2\", \"excerpt\": \"Extrait\", \"content\": \"Contenu\"}"
        cleaned = _clean_json_text(raw)
        data = json.loads(cleaned)
        self.assertEqual(data["title"], "Titre 2")


class AIServiceTestCase(TestCase):
    @override_settings(GEMINI_API_KEY="")
    def test_missing_api_key_raises_error(self):
        with self.assertRaises(GeminiAPIKeyMissingError):
            generate_blog_post_with_gemini(topic="Test 3D")

    @override_settings(GEMINI_API_KEY="fake-test-key")
    @patch("apps.blog.services.requests.post")
    def test_timeout_raises_timeout_error(self, mock_post):
        mock_post.side_effect = requests.exceptions.Timeout("Timed out")
        with self.assertRaises(GeminiTimeoutError):
            generate_blog_post_with_gemini(topic="Test 3D")

    @override_settings(GEMINI_API_KEY="fake-test-key")
    @patch("apps.blog.services.requests.post")
    def test_rate_limit_raises_rate_limit_error(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.status_code = 429
        mock_post.return_value = mock_resp
        with self.assertRaises(GeminiRateLimitError):
            generate_blog_post_with_gemini(topic="Test 3D")

    @override_settings(GEMINI_API_KEY="fake-test-key")
    @patch("apps.blog.services.requests.post")
    def test_successful_generation(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": "```json\n{\"title\": \"L'Avenir de la 3D\", \"excerpt\": \"Découvrez la 3D pour l'immobilier.\", \"content\": \"## Introduction\\n\\nLa 3D transforme l'architecture...\"}\n```"
                            }
                        ]
                    }
                }
            ]
        }
        mock_post.return_value = mock_resp

        result = generate_blog_post_with_gemini(topic="L'Avenir de la 3D", tone="professionnel")
        self.assertEqual(result["title"], "L'Avenir de la 3D")
        self.assertEqual(result["excerpt"], "Découvrez la 3D pour l'immobilier.")
        self.assertIn("La 3D transforme", result["content"])


class ArticleModelTestCase(TestCase):
    def test_article_status_sync(self):
        article = Article.objects.create(
            title="Article Test",
            slug="article-test",
            excerpt="Extrait",
            content="Contenu test " * 100,
            published_date="2026-09-05 20:00:00",
            status="draft",
        )
        self.assertFalse(article.is_published)
        self.assertFalse(article.ai_generated)

        # Update to published
        article.status = "published"
        article.save()
        self.assertTrue(article.is_published)


class AdminAIGenerateViewTestCase(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            username="admin_test",
            email="admin@example.com",
            password="adminpassword123"
        )
        self.client = Client()
        self.client.login(username="admin_test", password="adminpassword123")

    def test_admin_generate_ai_view_get(self):
        url = reverse("admin:blog_article_generate_ai")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Générateur d'articles")

    @override_settings(GEMINI_API_KEY="fake-test-key")
    @patch("apps.blog.admin.generate_blog_post_with_gemini")
    def test_admin_generate_ai_view_post_success(self, mock_gen):
        mock_gen.return_value = {
            "title": "Article Généré par IA",
            "excerpt": "Court résumé de test",
            "content": "## Titre Section\n\nCorps de l'article avec 500 mots..."
        }

        url = reverse("admin:blog_article_generate_ai")
        post_data = {
            "topic": "Modélisation 3D pour l'immobilier",
            "tone": "professionnel",
            "length": "moyen",
            "language": "fr",
            "author": "VR Creation AI",
        }

        response = self.client.post(url, post_data, follow=True)
        self.assertEqual(response.status_code, 200)

        # Check article was created as draft with ai_generated=True
        article = Article.objects.get(title="Article Généré par IA")
        self.assertEqual(article.status, "draft")
        self.assertFalse(article.is_published)
        self.assertTrue(article.ai_generated)
        self.assertEqual(article.author, "VR Creation AI")


class BlogRenderingAndDraftsTestCase(TestCase):
    def test_markdown_is_sanitized(self):
        from apps.blog.rendering import render_markdown
        html = render_markdown('# Titre\n\n<script>alert(1)</script>\n\n[x](javascript:alert(1)) <img src=x onerror=alert(1)>\n\n- a\n- b')
        self.assertNotIn('<script', html)
        self.assertNotIn('javascript:', html)
        self.assertNotIn('onerror', html)
        self.assertNotIn('<h1', html)
        self.assertIn('<h2', html)
        self.assertIn('<li>a</li>', html)

    def test_reading_time_recomputed_on_edit(self):
        from django.utils import timezone
        a = Article.objects.create(title='T', slug='t-reading', excerpt='e', content='mot ' * 100,
                                   published_date=timezone.now(), status='published')
        self.assertEqual(a.reading_time, 1)
        a.content = a.content_fr = 'mot ' * 1000
        a.save()
        self.assertEqual(a.reading_time, 5)
        self.assertEqual(a.word_count, 1000)

    def test_seeded_briefs_are_drafts_and_hidden(self):
        drafts = Article.objects.filter(slug_fr='prix-modelisation-3d-maroc')
        self.assertTrue(drafts.exists())
        self.assertFalse(Article.objects.filter(slug_fr__in=[
            'prix-modelisation-3d-maroc', 'prix-visite-virtuelle-360-maroc']).filter(is_published=True).exists())
        self.assertEqual(self.client.get('/fr/blog/prix-modelisation-3d-maroc/').status_code, 404)

    def test_published_article_page(self):
        from django.utils import timezone
        a = Article.objects.create(title='Article publié', title_fr='Article publié', slug='article-publie',
                                   slug_fr='article-publie', excerpt='Extrait', content='## Partie\n\nTexte **gras**',
                                   content_fr='## Partie\n\nTexte **gras**', published_date=timezone.now(), status='published')
        resp = self.client.get(a.get_absolute_url())
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '<strong>gras</strong>', html=False)
        self.assertContains(resp, 'BlogPosting')
        self.assertContains(resp, 'min de lecture')


class BlogCoverDisplayTestCase(TestCase):
    """Les couvertures 16:9 s'affichent entières (pas de recadrage) dans les cartes."""

    def setUp(self):
        import io, tempfile
        from PIL import Image
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.utils import timezone
        self._media = tempfile.TemporaryDirectory()
        self._override = override_settings(MEDIA_ROOT=self._media.name)
        self._override.enable()
        translation.activate('fr')
        buf = io.BytesIO()
        Image.new('RGB', (1400, 788), (30, 90, 140)).save(buf, 'PNG')
        cat = Category.objects.create(name='Conseils', slug='conseils-cover-test')
        self.articles = []
        for i in range(2):
            a = Article(title=f'Couverture {i}', title_fr=f'Couverture {i}', title_en=f'Cover {i}',
                        title_ar=f'غلاف {i}', slug=f'couverture-{i}', slug_fr=f'couverture-{i}',
                        slug_en=f'cover-{i}', slug_ar=f'ghilaf-{i}', excerpt='e', content='texte',
                        category=cat, published_date=timezone.now(), status='published')
            a.featured_image = SimpleUploadedFile(f'cover{i}.png', buf.getvalue(), content_type='image/png')
            a.save()
            self.articles.append(a)

    def tearDown(self):
        translation.activate('fr')  # les requêtes /ar/ laissent la langue active
        self._override.disable()
        self._media.cleanup()

    def _assert_uncropped(self, html):
        self.assertIn('aspect-video object-contain object-center', html)
        self.assertNotIn('object-cover', html.split('<main', 1)[-1].split('</main>', 1)[0])

    def test_list_cards_all_languages(self):
        for lang in ('fr', 'en', 'ar'):
            resp = self.client.get(f'/{lang}/blog/')
            self.assertEqual(resp.status_code, 200, lang)
            html = resp.content.decode()
            self._assert_uncropped(html)
            self.assertNotIn('relative h-48 overflow-hidden', html)
            self.assertIn('loading="lazy"', html)
            self.assertIn('.webp', html)

    def test_related_cards(self):
        resp = self.client.get(self.articles[0].get_absolute_url())
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode()
        self.assertIn('Couverture 1', html)
        self._assert_uncropped(html)
        self.assertNotIn('h-44 overflow-hidden', html)
