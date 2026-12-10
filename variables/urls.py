from django.http import request
from django.urls import path
from .views import *
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as authViews
from django.contrib.auth import views
from django.contrib.auth import views as auth_views
from django.contrib.auth import logout
from django.shortcuts import redirect



urlpatterns = [
    path('', Home_variables, name='home_variables'),
    path('archive/', Archive_variables, name='archive_variables'),
    path(
    'variables/<int:pk>/ajax/',
    variable_detail_ajax,
    name='variable_detail_ajax'
),
    
   
]
if settings.DEBUG:  # Только в режиме разработки
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) 
    
    
    