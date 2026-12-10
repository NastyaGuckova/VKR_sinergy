from django.conf.urls.static import static
from django.urls import path

from sensors import settings
from .views import *

urlpatterns = [
    path('', home_pages, name='home_pages'),
    
]



if settings.DEBUG:  # Только в режиме разработки
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)