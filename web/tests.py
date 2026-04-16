
from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import TestCase, override_settings


class SiteSmokeTests(TestCase):
    def test_construction_page_loads(self):
        response = self.client.get('/construction')
        self.assertEqual(response.status_code, 200)

    def test_admin_redirects_for_anonymous_user(self):
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 302)


class MediaServingTests(TestCase):
    @override_settings(SERVE_MEDIA=True)
    def test_media_file_is_publicly_served_when_enabled(self):
        with TemporaryDirectory() as tmpdir:
            media_root = Path(tmpdir)
            sample = media_root / 'test-public.txt'
            sample.write_text('public-media-ok')
            with self.settings(MEDIA_ROOT=media_root):
                response = self.client.get('/media/test-public.txt')
            self.assertEqual(response.status_code, 200)
            body = b''.join(response.streaming_content)
            self.assertEqual(body, b'public-media-ok')
