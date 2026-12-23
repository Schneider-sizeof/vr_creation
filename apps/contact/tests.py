import json
import re
import time
from unittest import mock

from django.test import TestCase

from apps.contact.models import ContactSubmission


class LeadAttributionTests(TestCase):
    def _post(self, **extra):
        data = {
            'name': 'Jean Test', 'email': 'jean@example.invalid', 'phone': '0600000000',
            'subject': 'Projet', 'sector': 'immobilier', 'message': 'Bonjour',
            'form_time': int(time.time()) - 10, 'website_url': '',
        }
        data.update(extra)
        with mock.patch('apps.contact.views.send_contact_submission_emails'):
            return self.client.post('/fr/contact/', data)

    def test_prefill_from_query_and_referer(self):
        resp = self.client.get('/fr/contact/?service=modelisation-3d&secteur=architecture&utm_source=linkedin',
                               HTTP_REFERER='http://testserver/fr/services/modelisation-3d/')
        html = resp.content.decode()
        self.assertIn('name="service_interest" value="modelisation-3d"', html)
        self.assertIn('name="utm_source" value="linkedin"', html)
        self.assertIn('name="source_page" value="http://testserver/fr/services/modelisation-3d/"', html)
        self.assertIn('value="architecture" selected', html)

    def test_submission_stores_attribution_and_lead_event_once(self):
        resp = self._post(service_interest='visites-virtuelles', utm_source='google', utm_medium='cpc',
                          referrer='https://www.google.com/', landing_page='/fr/')
        self.assertEqual(resp.status_code, 302)
        sub = ContactSubmission.objects.get()
        self.assertEqual(sub.language, 'fr')
        self.assertEqual(sub.service_interest, 'visites-virtuelles')
        self.assertEqual(sub.acquisition_channel, 'google / cpc')
        html = self.client.get(resp['Location']).content.decode()
        payload = json.loads(re.search(r'<script id="vr-lead-event" type="application/json">(.*?)</script>', html).group(1))
        self.assertEqual(payload['form_id'], 'contact')
        self.assertEqual(payload['lead_service'], 'visites-virtuelles')
        for pii in ('Jean', 'example.invalid', '0600000000', 'Bonjour'):
            self.assertNotIn(pii, json.dumps(payload))
        self.assertIn('noindex', html)
        # Reload: no second generate_lead.
        self.assertNotIn('vr-lead-event', self.client.get(resp['Location']).content.decode())

    def test_no_lead_event_without_submission(self):
        self.assertNotIn('vr-lead-event', self.client.get('/fr/contact/merci/').content.decode())

    def test_invalid_submission_no_event(self):
        resp = self._post(email='pas-un-email')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(ContactSubmission.objects.count(), 0)
        self.assertNotIn('vr-lead-event', self.client.get('/fr/contact/merci/').content.decode())

    def test_overlong_attribution_is_truncated_not_rejected(self):
        resp = self._post(utm_campaign='x' * 1000)
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(len(ContactSubmission.objects.get().utm_campaign), 150)


class ContactEmailTests(TestCase):
    """One submission = a notification to the business inbox + a confirmation to the visitor,
    both sent from contact@vrcreationcompany.com."""

    def test_notification_and_confirmation(self):
        from django.core import mail
        from django.test import override_settings
        with override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
                               DEFAULT_FROM_EMAIL='VR Creation <contact@vrcreationcompany.com>',
                               CONTACT_EMAIL='contact@vrcreationcompany.com'):
            for lang, word in (('fr', 'Confirmation'), ('en', 'Confirmation'), ('ar', 'تأكيد')):
                mail.outbox = []
                resp = self.client.post(f'/{lang}/contact/', {
                    'name': 'Jean Test', 'email': 'jean@example.invalid', 'phone': '0600000000',
                    'subject': 'Projet', 'sector': 'immobilier', 'message': 'Bonjour',
                    'form_time': int(time.time()) - 10, 'website_url': ''})
                self.assertEqual(resp.status_code, 302, lang)
                self.assertEqual(len(mail.outbox), 2, lang)
                notif, confirm = mail.outbox
                self.assertEqual(notif.to, ['contact@vrcreationcompany.com'])
                self.assertEqual(notif.reply_to, ['jean@example.invalid'])
                self.assertIn('Jean Test', notif.body)
                self.assertEqual(confirm.to, ['jean@example.invalid'])
                self.assertEqual(confirm.reply_to, ['contact@vrcreationcompany.com'])
                self.assertIn(word, confirm.subject)
                for m in (notif, confirm):
                    self.assertEqual(m.from_email, 'VR Creation <contact@vrcreationcompany.com>')
                    self.assertEqual(len(m.alternatives), 1)  # HTML + plain text
                self.client.cookies.clear()
