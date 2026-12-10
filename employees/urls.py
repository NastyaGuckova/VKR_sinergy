from django.urls import path
from .views import *


urlpatterns = [
    path('', Home_employees, name='home_employees'),
]