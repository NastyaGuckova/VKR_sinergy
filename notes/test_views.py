from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Note
from userprofile.models import UserProfile
from cryptography.fernet import Fernet
import io
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile

class ViewsTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='12345')
        self.user_profile = UserProfile.objects.create(user=self.user, department='Test Department')
        self.note = Note.objects.create(title='Test Note', content='Test Content', owner=self.user)
        self.secret_key = Fernet.generate_key()
        with open('notes/secret.key', 'wb') as key_file:
            key_file.write(self.secret_key)

    def test_upload_image(self):
        self.client.login(username='testuser', password='12345')
        image = Image.new('RGB', (100, 100))
        img_io = io.BytesIO()
        image.save(img_io, format='JPEG')
        img_io.seek(0)
        image_file = SimpleUploadedFile('test.jpg', img_io.read(), content_type='image/jpeg')
        response = self.client.post(reverse('upload_image'), {'image': image_file})
        self.assertEqual(response.status_code, 200)
        self.assertIn('url', response.json())

    def test_home_view(self):
        self.client.login(username='testuser', password='12345')
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home_notes.html')

    def test_create_notes(self):
        self.client.login(username='testuser', password='12345')
        response = self.client.post(reverse('create_notes'), {
            'name_note': 'New Note',
            'context': 'New Note Content',
            'shared': [self.user.username],
            'public': 'on'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Note.objects.filter(title='New Note').exists())

    def test_note_detail(self):
        self.client.login(username='testuser', password='12345')
        response = self.client.get(reverse('note_detail', args=[self.note.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'note_detail.html')

    def test_edit_note_post(self):
        self.client.login(username='testuser', password='12345')
        response = self.client.post(reverse('edit_note', args=[self.note.id]), {
            'context': 'Updated Content',
            'shared': [self.user.username]
        })
        self.assertEqual(response.status_code, 200)
        self.note.refresh_from_db()
        self.assertEqual(self.note.content, Fernet(self.secret_key).encrypt(b'Updated Content').decode())