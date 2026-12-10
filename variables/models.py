from django.db import models
from tasks.models import Department
from django.contrib.auth.models import User

class Variable(models.Model):
    name = models.CharField("Переменная", max_length=255)
    unit = models.CharField("Единица измерения", max_length=50, blank=True, default="")
    assignment = models.CharField("Назначение переменной", max_length=500, blank=True, null=True)
    initial_value = models.CharField("Начальное значение", max_length=50, blank=True, null=True)
    set_value = models.CharField("Установленное значение", max_length=50, blank=True, null=True)
    location_project = models.CharField("Расположение переменной, проект", max_length=255, blank=True, null=True)
    changed_at = models.DateTimeField("Дата изменения", auto_now=True)  # автоматически обновляется при сохранении
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Кем изменено")
    is_done = models.BooleanField("Архивная переменная", default=False)

    class Meta:
        verbose_name = "Переменная"
        verbose_name_plural = "Переменные"

    def __str__(self):
        return f"{self.name} ({self.assignment or 'без назначения'})"
    
class ChangeLog(models.Model):
    variable = models.ForeignKey(Variable, on_delete=models.CASCADE, related_name='change_logs', verbose_name="Переменная")
    old_value = models.TextField("Старое значение", blank=True, null=True)
    new_value = models.TextField("Новое значение", blank=True, null=True)
    reason_text = models.TextField("Текст причины", blank=True, null=True)
    reason_file = models.FileField("Файл причины", upload_to='Variables_reasons/', blank=True, null=True)
    changed_at = models.DateTimeField("Дата изменения", auto_now_add=True)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Кем изменено")
    is_edit = models.BooleanField("Редактирование", default=False) 
    class Meta:
        verbose_name = "История изменений"
        verbose_name_plural = "Истории изменений"
        ordering = ['-changed_at']

    def __str__(self):
        return f"Изменение {self.variable.name} от {self.changed_at.strftime('%Y-%m-%d %H:%M')}"    