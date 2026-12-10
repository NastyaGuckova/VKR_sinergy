from django.db import models
from django.contrib.auth.models import User
import uuid

class Note(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)  # Поле для хранения даты и времени последнего изменения
    owner = models.ForeignKey(User, on_delete=models.CASCADE)  # Владелец заметки
    shared_with = models.ManyToManyField(User, related_name='shared_notes', blank=True)  # Пользователи, с которыми расшарена заметка
    is_public = models.BooleanField(default=False)  # Публичная заметка
    
def __str__(self):
    return self.title