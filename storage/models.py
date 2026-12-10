from django.db import models
from tasks.models import Department
from django.contrib.auth.models import User


class Storage(models.Model):
    name = models.CharField("Наименование", max_length=255)
    sap = models.IntegerField( unique=True, blank=True, null=True)
    quantity = models.PositiveIntegerField("Количество", default=0)
    unit = models.CharField("Ед.изм", max_length=20, default='шт')
    category = models.CharField("Категория", max_length=100)
    added_by = models.ForeignKey(User, verbose_name="Добавил", on_delete=models.SET_NULL, null=True, blank=True)
    department = models.ForeignKey(Department, verbose_name="Отдел", on_delete=models.SET_NULL, null=True, blank=True)
    incoming = models.DateField(blank=True, null=True)
    outgoing = models.DateField(blank=True, null=True)
    comment = models.TextField("Комментарий", blank=True, null=True)
    location = models.CharField('Место хранени', max_length=100, blank=True, null=True)
    manufacturer = models.CharField('Производитель', max_length=30, blank=True, null=True)
    serial = models.CharField('Серийный №',max_length=20,blank=True, null=True)
    min_stock =  models.IntegerField(blank=True, null=True)
    def str(self):
        return self.name
    class Meta:
        ordering =['name']
class History(models.Model):
    quantity = models.IntegerField( blank=True, null=True)
    operation = models.CharField( max_length=20, blank=True, null=True)
    storage = models.ForeignKey(Storage, verbose_name="Материал", on_delete=models.CASCADE, related_name='histories')
    changed_at = models.DateTimeField("Дата изменения", auto_now_add=True)
    changed_by = models.ForeignKey(User, verbose_name="Изменил", on_delete=models.SET_NULL, null=True, blank=True)
    change_details = models.TextField("Описание изменений")

    def str(self):
        return f"Изменение {self.storage.name} от {self.changed_at}"
    
#Message submission rate for this client has exceeded the configured limit',    
# malyimv@suek.ru
# MaxCOD125--V))
# malyimv@ntk-corp.ru
# NastyaCOD41280))    