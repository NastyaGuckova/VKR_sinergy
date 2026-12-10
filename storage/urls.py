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
    path('', Home, name='storage'),
    path('add_material', Add_material, name='Add_material'),
    path('<int:id>/', Single_storage, name='single_storage'),
    path('edit/<int:id>/', Edit_single_storage, name='edit_single_storage'),
    path('del/<int:id>/', Delite_material, name ='del_material' ),
    path('otchet', Otchet, name ='otchet' )
    
    #path('autocomplete_name/', autocomplete_name, name='autocomplete_name'),
    #path('autocomplete_sap/', autocomplete_sap, name='autocomplete_sap'),
]
if settings.DEBUG:  # Только в режиме разработки
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) 
    
    
     