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

def logout_view(request):
    logout(request)
    return redirect('../../../userpofile/login')  # Укажите имя URL-адреса страницы после выхода (например, логин)

urlpatterns = [
    path('', Home, name='home_task'),
    path('task_create', Task_create , name='task_create'),
    path('task/<int:id>/', Single_task, name='task_t'),
    path('mytask', Mytask , name='mytask'),
    path('task/edit/<int:id>/', Edit_task , name='task_edit'),
    path('logout/', logout_view, name='logout'),
    path('archive', Archive, name='archive'),
    path('responsible', Responsible, name='responsible'),
    path('tour', Home2, name='tour'),
]
if settings.DEBUG:  # Только в режиме разработки
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)