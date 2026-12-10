# admin.py

from django.contrib import admin
from .models import Variable, ChangeLog

@admin.register(Variable)
class VariableAdmin(admin.ModelAdmin):
    list_display = ('name', 'assignment', 'set_value', 'location_project', 'changed_at', 'changed_by')
    list_filter = ('changed_at', 'location_project', 'changed_by')
    search_fields = ('name', 'assignment', 'set_value')
    readonly_fields = ('changed_at',)
    date_hierarchy = 'changed_at'

@admin.register(ChangeLog)
class ChangeLogAdmin(admin.ModelAdmin):
    list_display = ('variable', 'changed_by', 'changed_at', 'has_reason_file')
    list_filter = ('changed_at', 'changed_by')
    search_fields = ('variable__name', 'reason_text')
    readonly_fields = ('changed_at',)
    date_hierarchy = 'changed_at'

    # Дополнительное поле для удобства: есть ли файл?
    def has_reason_file(self, obj):
        return bool(obj.reason_file)