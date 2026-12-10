from django.conf.urls.static import static
from django.urls import path

from sensors import settings
from .views import *

urlpatterns = [

    path('', Sensors , name='materials'),
    path('periodicity/', Periodicity , name='periodicity'),
    path('vo/', Vo , name='vo'),
    path('conveer/', Conveer , name='conveer'),
    path('sr1/', Sr1 , name='sr1'),
    path('sr2/', Sr2 , name='sr2'),
    path('sr3/', Sr3 , name='sr3'),
    path('sr4/', Sr4 , name='sr4'),
    path('sp1/', Sp1 , name='sp1'),
    path('sp2/', Sp2 , name='sp2'),
    path('smrk1/', Smrk1 , name='smrk1'),
    path('smrk2/', Smrk2 , name='smrk2'),
    path('s_ch/', S_ch , name='s_ch'),
    path('vo1/', Vo1 , name='vo1'),
    path('vo2/', Vo2 , name='vo2'),
    path('stat/', Stat , name='stat'),
]



if settings.DEBUG:  # Только в режиме разработки
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)