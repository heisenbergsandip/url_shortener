from django.test import TestCase, Client
from django.contrib.auth.models import User
from .models import ShortURL
from .utils import generate_short_key


class URLShortenerTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
    
    def test_user_can_register(self):
        response = self.client.post('/accounts/register/', {
            'username': 'newuser',
            'password1': 'testpass456',
            'password2': 'testpass456'
        })
        self.assertEqual(User.objects.count(), 2)
    
    def test_user_can_login(self):
        response = self.client.post('/accounts/login/', {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, 302)
    
    def test_generate_short_key(self):
        key = generate_short_key('https://example.com', 1)
        self.assertTrue(len(key) <= 7)
        self.assertTrue(key.isalnum())
    
    def test_create_short_url(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post('/create/', {
            'original_url': 'https://example.com/test'
        })
        self.assertEqual(ShortURL.objects.count(), 1)
        url = ShortURL.objects.first()
        self.assertEqual(url.user, self.user)
        self.assertEqual(url.original_url, 'https://example.com/test')
    
    def test_short_url_redirect(self):
        url = ShortURL.objects.create(
            user=self.user,
            original_url='https://example.com',
            short_key='abc123'
        )
        response = self.client.get(f'/{url.short_key}/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, 'https://example.com')
    
    def test_click_count_increments(self):
        url = ShortURL.objects.create(
            user=self.user,
            original_url='https://example.com',
            short_key='xyz789'
        )
        self.client.get(f'/{url.short_key}/')
        url.refresh_from_db()
        self.assertEqual(url.click_count, 1)
    
    def test_custom_alias(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post('/create/', {
            'original_url': 'https://example.com/custom',
            'custom_alias': 'mylink'
        })
        url = ShortURL.objects.get(short_key='mylink')
        self.assertEqual(url.original_url, 'https://example.com/custom')
    
    def test_user_can_only_see_own_urls(self):
        other_user = User.objects.create_user(username='other', password='pass')
        ShortURL.objects.create(user=other_user, original_url='https://other.com', short_key='other1')
        
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'https://other.com')
