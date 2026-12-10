from django.db import models
from tasks.models import Department
from django.contrib.auth.models import User
# Create your models here.

class Statistics(models.Model):
    operation = models.CharField('Операция' ,max_length=30, )
    description = models.TextField('Описание', blank=True)
    dapartment = models.ForeignKey(Department, verbose_name='Отдел', on_delete=models.CASCADE)
    user =  models.ForeignKey(User, verbose_name="Пользователь", on_delete=models.CASCADE, blank=True)
    datetiim = models.DateTimeField(auto_now_add=True)
    application = models.CharField(max_length=5, blank=True)
        
    def str(self):  
        return self.name