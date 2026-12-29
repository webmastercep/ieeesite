from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from .models import Blog, Event, Photo, Poster


class SiteSmokeTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    def test_execom_page_loads(self):
        response = self.client.get('/execom')
        self.assertEqual(response.status_code, 200)

    def test_construction_page_loads(self):
        response = self.client.get('/construction')
        self.assertEqual(response.status_code, 200)

    def test_missing_event_returns_404(self):
        self.assertEqual(self.client.get('/events/999999').status_code, 404)
        self.assertEqual(self.client.get('/events/not-an-id').status_code, 404)

    def test_missing_blog_returns_404(self):
        self.assertEqual(self.client.get('/blog/999999').status_code, 404)
        self.assertEqual(self.client.get('/blog/not-an-id').status_code, 404)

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


class TemplateContextRegressionTests(TestCase):
    def setUp(self):
        self._tmpdir = TemporaryDirectory()
        self._media_override = override_settings(MEDIA_ROOT=Path(self._tmpdir.name))
        self._media_override.enable()

    def tearDown(self):
        self._media_override.disable()
        self._tmpdir.cleanup()

    def _image_file(self, name):
        return SimpleUploadedFile(name, b'filecontent', content_type='image/jpeg')

    def test_events_page_renders_event_from_context(self):
        Event.objects.create(
            name='Launch Event',
            image=self._image_file('event.jpg'),
            short_des='Hello',
            long_desc='Details',
        )
        response = self.client.get('/events')
        self.assertContains(response, 'Launch Event')

    def test_blog_page_renders_blog_from_context(self):
        Blog.objects.create(
            heading='Branch Blog',
            content='Content',
            author_name='Author',
            author_desig='Chair',
            image=self._image_file('blog.jpg'),
        )
        response = self.client.get('/blog')
        self.assertContains(response, 'Branch Blog')

    def test_home_page_renders_dynamic_media_sections(self):
        poster = Poster.objects.create(image=self._image_file('poster.jpg'))
        photo = Photo.objects.create(image=self._image_file('photo.jpg'))
        response = self.client.get('/')
        self.assertContains(response, poster.image.url)
        self.assertContains(response, photo.image.url)

    def test_home_page_falls_back_to_static_media_when_db_empty(self):
        response = self.client.get('/')
        self.assertContains(response, '/static/images/p1.png')
        self.assertContains(response, '/static/images/1.JPG')
