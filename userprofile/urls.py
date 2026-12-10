from django.urls import path
from .views import *
from django.contrib.auth import logout

app_name = 'accounts'

def logout_view(request):
    logout(request)
    return redirect('../../../userprofile/login')  # Укажите имя URL-адреса страницы после выхода (например, логин)

urlpatterns = [
    path('login', user_login, name='login'),
    path('', Home_user, name='profile'),
    path('logout/', logout_view, name='logout'),
    path('password-change/', CustomPasswordChangeView.as_view(), name='password_change'),
    path('password-change/done/', CustomPasswordChangeDoneView.as_view(), name='password_change_done'),
    path('edit_homepage/', Edit_homepage, name='edit_homepage'),
    path('my_vacation/', My_vacation, name='my_vacation'),
]