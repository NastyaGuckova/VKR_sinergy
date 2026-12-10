from django.conf.urls.static import static
from django.urls import path

from sensors import settings
from .views import *

urlpatterns = [
    path('', Home, name='home'),
    path('note/<uuid:uuid>/', Note_detail, name='note_detail'),  # URL для просмотра поста
    path('create_note/', Create_notes, name='Create_notes'),
    path('note/edit_note/<uuid:uuid>', Edit_note, name='edit_notes'),
    path('upload_image/', upload_image, name='upload_image'),
    
]



if settings.DEBUG:  # Только в режиме разработки
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)