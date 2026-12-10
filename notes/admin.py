from django.contrib import admin
from .models import *




@admin.register(Note)
class SensorAdmin(admin.ModelAdmin):
    list_display = ('id', 'title' ,'content', 'owner') 

