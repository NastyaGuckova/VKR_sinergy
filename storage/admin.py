from django.contrib import admin
from .models import *




@admin.register(Storage)
class SensorAdmin(admin.ModelAdmin):
    list_display = ('name', 'id' ,) 
# Register your models here.

@admin.register(History)
class SensorAdmin(admin.ModelAdmin):
    list_display = ('change_details','operation', 'changed_by') 