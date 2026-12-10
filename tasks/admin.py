from django.contrib import admin
from .models import *
# Register your models here.


@admin.register(Task)
class SensorAdmin(admin.ModelAdmin):
    list_display = ( 'id' ,'initiator', 'date_create', 'date_next')

@admin.register(Objects)
class SensorAdmin(admin.ModelAdmin):
    list_display = ( 'id' , 'name')

@admin.register(Comment)
class SensorAdmin(admin.ModelAdmin):
    list_display = ( 'initiator', 'date_create')

@admin.register(Section_task)
class SensorAdmin(admin.ModelAdmin):
    list_display = ( 'status', 'description', 'deadline')

@admin.register(Department)
class SensorAdmin(admin.ModelAdmin):
    list_display = ('name',)