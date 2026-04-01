from django.test import TestCase


class SiteSmokeTests(TestCase):
    def test_construction_page_loads(self):
        response = self.client.get('/construction')
        self.assertEqual(response.status_code, 200)

    def test_admin_redirects_for_anonymous_user(self):
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 302)
