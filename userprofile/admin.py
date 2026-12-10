from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile
from .models import Vacation

class UserInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Доп. информация'


# Определяем новый класс настроек для модели User
class UserAdmin(UserAdmin):
    inlines = (UserInline, )

@admin.register(Vacation)
class SensorAdmin(admin.ModelAdmin):
    list_display = ( 'status' ,'date_start', 'date_end')


# Перерегистрируем модель User
admin.site.unregister(User)
admin.site.register(User, UserAdmin)