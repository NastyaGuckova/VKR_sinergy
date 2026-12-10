from django.shortcuts import render, redirect
from django.conf import settings
from userprofile.models import *

# Create your views here.

def home_pages(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    
    
    context = {
        'title': 'Главная',
    }
    return render(request, 'home_pages.html', {
        'yourname': u, 
        'context': context, 
        'media_root': settings.MEDIA_URL
    })
    