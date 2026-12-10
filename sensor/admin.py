from django.contrib import admin
from .models import *




@admin.register(Equipment)
class SensorAdmin(admin.ModelAdmin):
    list_display = ('name', 'id' ,'time') 
# Register your models here.
@admin.register(Sensor)
class SensorAdmin(admin.ModelAdmin):
    list_display = ('name', 'date', 'equipment', 'date_next', 'before_date') 

@admin.register(Kip)
class SensorAdmin(admin.ModelAdmin):
    list_display = ('name', 'id') 

@admin.register(History)
class SensorAdmin(admin.ModelAdmin):
    list_display = ('date', 'quantity', )     

